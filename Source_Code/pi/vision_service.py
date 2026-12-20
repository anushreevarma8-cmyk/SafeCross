"""Camera service: perception + red-light violation capture + ANPR + FASTag penalty (mock).

Publishes  safecross/perception  {count, speed_kmh, ped_in_crosswalk}
Listens    safecross/phase       {state, red}   (from engine.py)
"""
import json
import os
import time
import cv2
import paho.mqtt.client as mqtt

from config import CFG
from perception import Perception
from anpr import read_plate
from fastag import MockFastagClient


def open_camera():
    try:
        from picamera2 import Picamera2
        cam = Picamera2(); cam.configure(cam.create_video_configuration(main={"size": (640, 480), "format": "RGB888"})); cam.start()
        return lambda: cam.capture_array()
    except Exception:
        cap = cv2.VideoCapture(CFG.CAMERA_INDEX)
        return lambda: cap.read()[1]


def main():
    grab, per, fastag = open_camera(), Perception(CFG), MockFastagClient()
    os.makedirs("evidence", exist_ok=True)
    state = {"red": False}

    cli = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
    cli.on_connect = lambda c, u, f, rc, p=None: c.subscribe(CFG.T_PHASE)
    def on_msg(c, u, m):
        try: state["red"] = bool(json.loads(m.payload).get("red"))
        except ValueError: pass
    cli.on_message = on_msg
    cli.connect(CFG.MQTT_HOST, CFG.MQTT_PORT); cli.loop_start()

    last_pub, n = 0.0, 0
    while True:
        frame = grab()
        if frame is None:
            time.sleep(0.05); continue
        n += 1
        if n % 2:                       # process every 2nd frame to save CPU on the Pi
            continue
        now = time.time()
        r = per.update(frame, now)
        if now - last_pub >= 0.5:
            last_pub = now
            cli.publish(CFG.T_PERCEPTION, json.dumps({k: r[k] for k in ("count", "speed_kmh", "ped_in_crosswalk")}))
        if state["red"]:
            for ev in r["crossings"]:   # vehicle crossed the stop line while vehicles have RED
                plate = read_plate(frame, ev["box"])
                jpg = f"evidence/{int(now)}_{plate or 'unreadable'}.jpg"
                cv2.imwrite(jpg, frame)
                if plate:
                    res = fastag.penalise(plate)
                    cli.publish(CFG.T_VIOLATION, json.dumps({"plate": plate, "evidence": jpg, **res}))
                    print("violation:", plate, res["status"])


if __name__ == "__main__":
    main()
