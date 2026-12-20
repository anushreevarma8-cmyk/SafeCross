"""Test the engine without hardware.

  python simulate_pods.py          # offline: runs the controller in simulated time, prints the timeline
  python simulate_pods.py --mqtt   # publishes fake pod telemetry + a button press to a real broker
                                   # (run engine.py in another terminal and watch it respond)
"""
import json
import math
import sys
import time

from config import CFG
from engine import Controller


def fake_arrivals(t):
    """Platoons every ~45 s: busy for ~15 s, then a lull."""
    return int(round(7 + 5 * math.sin(2 * math.pi * t / 45))) if (t % 45) < 20 else 2


class OraclePredictor:
    """Stands in for the trained XGBoost + LSTM models: it simply knows the fake traffic pattern."""
    def __init__(self): self.t = 0.0
    def update(self, t, density, speed): self.t = t
    def forecast(self, H): return [fake_arrivals(self.t + k) for k in range(H)]


def offline():
    ctl, t, step = Controller(CFG, predictor=OraclePredictor(), now=0.0), 0.0, 0.2
    presses = [(10.0, "A"), (11.5, "A"), (13.0, "A"), (14.0, "B")]
    res, state_log = [], None
    while t < 120:
        for pod in CFG.PODS:
            ctl.on_telemetry(pod, {"arrivals_10s": fake_arrivals(t), "speed_cms": 300}, t)
        for pt, pod in [p for p in presses if abs(p[0] - t) < step / 2]:
            res.append((pt, pod, ctl.on_request(pod, t)))
        cmd = ctl.tick(t)
        if cmd["state"] != state_log:
            state_log = cmd["state"]
            print(f"t={t:6.1f}s  {cmd['state']:<10} veh={cmd['veh']} ped={cmd['ped']} wait={cmd['wait']}s")
        t += step
    print("\nPress results:", res)
    print("Event log:")
    for ts, msg in ctl.events:
        print(f"  [{ts:6.1f}] {msg}")
    waited = [e for e in ctl.events if "state -> CROSSING" in e[1]]
    assert waited and waited[0][0] - 10.0 <= CFG.MAX_WAIT_S, "pedestrian waited longer than the cap"
    print(f"\nOK: pedestrian green started {waited[0][0] - 10.0:.1f} s after the first press (cap {CFG.MAX_WAIT_S:.0f} s)")


def online():
    import paho.mqtt.client as mqtt
    cli = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    cli.connect(CFG.MQTT_HOST, CFG.MQTT_PORT); cli.loop_start()
    t0 = time.time()
    while True:
        t = time.time() - t0
        for pod in CFG.PODS:
            cli.publish(CFG.t_tel(pod), json.dumps({"pod": pod, "arrivals_10s": fake_arrivals(t), "speed_cms": 300}))
        if 5 < t < 5.6:
            cli.publish(CFG.T_REQUEST, json.dumps({"pod": "A"})); print("button press from pod A")
        time.sleep(0.5)


if __name__ == "__main__":
    online() if "--mqtt" in sys.argv else offline()
