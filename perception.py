"""Traffic perception: YOLO + OpenCV vehicle detection, tracking, speed and stop-line crossing.

Falls back to OpenCV background subtraction if ultralytics/YOLO is not installed.
On a Pi 3B+ run YOLOv8n at 320 px and process every 2nd-3rd frame (or export to NCNN).
"""
import math
import cv2
import numpy as np

COCO_VEHICLES = [1, 2, 3, 5, 7]     # bicycle, car, motorcycle, bus, truck
COCO_PERSON = 0


class Perception:
    def __init__(self, cfg, use_yolo=True):
        self.cfg, self.model = cfg, None
        if use_yolo:
            try:
                from ultralytics import YOLO
                self.model = YOLO("yolov8n.pt")
            except Exception as e:
                print("[perception] YOLO unavailable, using background subtraction:", e)
        self.bg = cv2.createBackgroundSubtractorMOG2(history=300, varThreshold=40, detectShadows=False)
        self.tracks, self.next_id = {}, 0

    def detect(self, frame):
        veh, ppl = [], []
        if self.model is not None:
            r = self.model(frame, imgsz=320, verbose=False, classes=COCO_VEHICLES + [COCO_PERSON])[0]
            for b, c in zip(r.boxes.xyxy.cpu().numpy(), r.boxes.cls.cpu().numpy()):
                (ppl if int(c) == COCO_PERSON else veh).append(tuple(int(v) for v in b))
        else:
            mask = self.bg.apply(frame)
            mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8))
            for cnt in cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)[0]:
                if cv2.contourArea(cnt) > 800:
                    x, y, w, h = cv2.boundingRect(cnt); veh.append((x, y, x + w, y + h))
        return veh, ppl

    def update(self, frame, now):
        veh, ppl = self.detect(frame)
        L, events, used = self.cfg.STOP_LINE_Y, [], set()
        for (x1, y1, x2, y2) in veh:
            cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
            best, bd = None, 60.0
            for tid, t in self.tracks.items():
                d = math.hypot(cx - t["cx"], cy - t["cy"])
                if d < bd and tid not in used: best, bd = tid, d
            if best is None:
                best = self.next_id; self.next_id += 1
                self.tracks[best] = {"cx": cx, "cy": cy, "t": now, "v": 0.0, "flag": False}
            t = self.tracks[best]; used.add(best)
            dt = max(1e-3, now - t["t"])
            v = math.hypot(cx - t["cx"], cy - t["cy"]) / dt / self.cfg.PX_PER_M * 3.6   # km/h
            crossed = (t["cy"] - L) * (cy - L) < 0
            t["v"] = 0.6 * t["v"] + 0.4 * v
            t.update(cx=cx, cy=cy, t=now, box=(x1, y1, x2, y2))
            if crossed:
                events.append({"id": best, "box": (x1, y1, x2, y2)})
        self.tracks = {k: t for k, t in self.tracks.items() if now - t["t"] < 1.5}
        rx1, ry1, rx2, ry2 = self.cfg.CROSSWALK_ROI
        ped = any(rx1 < (a + c) / 2 < rx2 and ry1 < (b + d) / 2 < ry2 for a, b, c, d in ppl)
        speeds = [t["v"] for t in self.tracks.values()]
        return {"count": len(self.tracks), "speed_kmh": float(np.mean(speeds)) if speeds else 0.0,
                "ped_in_crosswalk": bool(ped), "crossings": events}
