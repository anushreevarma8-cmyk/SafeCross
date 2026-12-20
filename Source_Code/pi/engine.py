"""SafeCross Intelligence Engine (runs on the Raspberry Pi 3B+).

State machine:  MONITOR -> WAITING -> AMBER -> RED_CLEAR -> CROSSING -> FLASH -> VERIFY -> MONITOR
The Controller class has no MQTT inside it, so it can be tested offline (see simulate_pods.py).
"""
import csv
import json
import math
import os
import time

from config import CFG
from predictor import DensityPredictor
from scheduler import plan_window


class Controller:
    def __init__(self, cfg=CFG, predictor=None, now=0.0):
        self.cfg = cfg
        self.pred = predictor or DensityPredictor(cfg)
        self.state, self.t_state = "MONITOR", now
        self.pending, self.first_req, self.queue, self.dup = False, None, [], 0
        self.plan_start, self._last_plan, self._last_feed = None, -1e9, -1e9
        self.last_cross_end = -1e9
        self.crosswalk_clear = True
        self.tel = {p: {"arrivals": 0, "speed": 0.0, "ts": -1e9} for p in cfg.PODS}
        self.events = []

    def log(self, now, msg):
        self.events.append((round(now, 1), msg))

    # ---- inputs ----
    def on_telemetry(self, pod, d, now):
        if pod in self.tel:
            self.tel[pod] = {"arrivals": d.get("arrivals_10s", 0),
                             "speed": abs(d.get("speed_cms", 0.0)) * 0.036, "ts": now}

    def on_perception(self, d):
        self.crosswalk_clear = not d.get("ped_in_crosswalk", False)

    def on_request(self, pod, now):
        if self.state in ("MONITOR", "WAITING"):
            if not self.pending:
                self.pending, self.first_req, self.queue = True, now, [pod]
                self.state, self.t_state, self.plan_start = "WAITING", now, None
                self.log(now, f"request registered from pod {pod}")
                return "registered"
            if pod in self.queue:
                self.dup += 1
                self.log(now, f"repeat press from pod {pod} ignored")
                return "duplicate"
            self.queue.append(pod)
            self.log(now, f"request from pod {pod} queued into the same window")
            return "queued"
        self.log(now, f"press from pod {pod} during a crossing cycle ignored")
        return "ignored"

    # ---- helpers ----
    def density(self, now):
        live = [v for v in self.tel.values() if now - v["ts"] <= self.cfg.TELEMETRY_STALE_S]
        if not live:
            return 0.0, 0.0
        return float(sum(v["arrivals"] for v in live)), sum(v["speed"] for v in live) / len(live)

    def _enter(self, state, now):
        self.state, self.t_state = state, now
        self.log(now, f"state -> {state}")

    # ---- main loop ----
    def tick(self, now):
        c = self.cfg
        if now - self._last_feed >= 1.0:
            self._last_feed = now
            dens, spd = self.density(now)
            self.pred.update(now, dens, spd)

        s, dt = self.state, now - self.t_state
        if s == "WAITING":
            if self.plan_start is None or now - self._last_plan >= 1.0:
                self._last_plan = now
                fc = self.pred.forecast(c.HORIZON_S)
                plan = plan_window(now, self.first_req, self.last_cross_end, fc, c)
                if self.plan_start is None or abs(plan.start - self.plan_start) > 0.5:
                    self.log(now, f"plan: interrupt in {plan.start - now:.0f} s ({plan.reason})")
                self.plan_start = plan.start
            if now >= self.plan_start:
                self._enter("AMBER", now)
        elif s == "AMBER" and dt >= c.AMBER_S:
            self._enter("RED_CLEAR", now)
        elif s == "RED_CLEAR" and dt >= c.ALL_RED_S:
            self._enter("CROSSING", now)
        elif s == "CROSSING" and dt >= c.crossing_s - c.FLASH_S:
            self._enter("FLASH", now)
        elif s == "FLASH" and dt >= c.FLASH_S:
            self._enter("VERIFY", now)
        elif s == "VERIFY" and (self.crosswalk_clear or dt >= c.VERIFY_TIMEOUT_S):
            self.pending, self.queue, self.first_req = False, [], None
            self.last_cross_end = now
            self._enter("MONITOR", now)
            self.log(now, "crosswalk verified clear: traffic released")
        return self.commands(now)

    def commands(self, now):
        c, s = self.cfg, self.state
        veh, ped, wait = "G", "W", 0
        if s == "WAITING":
            wait = max(0, math.ceil((self.plan_start or now) - now + c.AMBER_S + c.ALL_RED_S))
        elif s == "AMBER":
            veh, wait = "A", max(0, math.ceil(c.AMBER_S - (now - self.t_state) + c.ALL_RED_S))
        elif s == "RED_CLEAR":
            veh, wait = "R", max(0, math.ceil(c.ALL_RED_S - (now - self.t_state)))
        elif s == "CROSSING":
            veh, ped, wait = "R", "C", max(0, math.ceil(c.crossing_s - (now - self.t_state)))
        elif s == "FLASH":
            veh, ped, wait = "R", "F", max(0, math.ceil(c.FLASH_S - (now - self.t_state)))
        elif s == "VERIFY":
            veh = "R"
        return {"veh": veh, "ped": ped, "wait": wait, "req": 1 if self.pending else 0, "state": s}


def main():
    import paho.mqtt.client as mqtt
    ctl = Controller(CFG, now=time.time())
    os.makedirs("data", exist_ok=True)
    log_f = open("data/density_log.csv", "a", newline="")
    log_w = csv.writer(log_f)

    cli = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)

    def on_connect(c, u, f, rc, p=None):
        for pod in CFG.PODS:
            c.subscribe(CFG.t_tel(pod))
        c.subscribe([(CFG.T_REQUEST, 0), (CFG.T_PERCEPTION, 0)])
        print("engine connected to broker")

    def on_message(c, u, m):
        try:
            d = json.loads(m.payload)
        except ValueError:
            return
        now = time.time()
        if m.topic == CFG.T_REQUEST:
            ctl.on_request(d.get("pod", "?"), now)
        elif m.topic == CFG.T_PERCEPTION:
            ctl.on_perception(d)
        else:
            ctl.on_telemetry(d.get("pod", "?"), d, now)

    cli.on_connect, cli.on_message = on_connect, on_message
    cli.connect(CFG.MQTT_HOST, CFG.MQTT_PORT)
    cli.loop_start()

    seen, last_pub = 0, 0.0
    while True:
        now = time.time()
        cmd = ctl.tick(now)
        if now - last_pub >= 0.5:                       # heartbeat keeps pods out of fail-safe mode
            last_pub = now
            for pod in CFG.PODS:
                cli.publish(CFG.t_cmd(pod), json.dumps(cmd))
            cli.publish(CFG.T_PHASE, json.dumps({"state": cmd["state"], "red": cmd["veh"] == "R"}))
            d, s = ctl.density(now)
            log_w.writerow([round(now, 1), d, round(s, 1), time.localtime(now).tm_hour]); log_f.flush()
        for ts, msg in ctl.events[seen:]:
            print(f"[{ts}] {msg}")
        seen = len(ctl.events)
        time.sleep(0.1)


if __name__ == "__main__":
    main()
