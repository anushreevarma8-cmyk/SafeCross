"""Near-future traffic forecast: XGBoost (direct multi-horizon) + LSTM, with a safe fallback.

Density = vehicle arrivals per 10 s seen by both pods. If no trained model is present the
predictor falls back to a smoothed trend, so the system always works.
"""
import collections
import os
import time
import numpy as np

HORIZONS = (5, 10, 20)
LSTM_STEPS, LSTM_OUT, MAX_DENSITY = 30, 20, 20.0


def features(series6, speed, hour_frac):
    return np.r_[series6, speed, hour_frac].reshape(1, -1)


class DensityPredictor:
    def __init__(self, cfg, model_dir="models"):
        self.cfg = cfg
        self.hist = collections.deque(maxlen=180)       # (t, density, speed_kmh)
        self.xgb, self.lstm = {}, None
        self._load(model_dir)

    def _load(self, d):
        try:
            import xgboost as xgb
            for h in HORIZONS:
                p = os.path.join(d, f"xgb_h{h}.json")
                if os.path.exists(p):
                    m = xgb.XGBRegressor(); m.load_model(p); self.xgb[h] = m
        except Exception as e:
            print("[predictor] XGBoost unavailable:", e)
        p = os.path.join(d, "lstm.keras")
        if os.path.exists(p):
            try:
                from tensorflow import keras
                self.lstm = keras.models.load_model(p)
            except Exception as e:
                print("[predictor] LSTM unavailable:", e)

    def update(self, t, density, speed_kmh):
        self.hist.append((t, float(density), float(speed_kmh)))

    def _series(self, n):
        v = [h[1] for h in self.hist][-n:] or [0.0]
        return np.array([v[0]] * (n - len(v)) + v, dtype=float)

    def _baseline(self, H):
        s = self._series(15)
        level, trend = s[-5:].mean(), (s[-5:].mean() - s[:5].mean()) / 10.0
        return np.array([max(0.0, level + trend * k * 0.5) for k in range(1, H + 1)])

    def _xgb(self, H):
        lt = time.localtime()
        x = features(self._series(6), self.hist[-1][2] if self.hist else 0.0,
                     (lt.tm_hour + lt.tm_min / 60) / 24)
        hs = sorted(self.xgb)
        ys = [float(self._series(1)[-1])] + [float(self.xgb[h].predict(x)[0]) for h in hs]
        return np.interp(np.arange(1, H + 1), [0] + hs, ys)

    def _lstm(self, H):
        seq = (self._series(LSTM_STEPS) / MAX_DENSITY).reshape(1, LSTM_STEPS, 1)
        out = self.lstm.predict(seq, verbose=0)[0] * MAX_DENSITY
        out = np.r_[out, [out[-1]] * max(0, H - len(out))]
        return out[:H]

    def forecast(self, H):
        parts = [self._baseline(H)]
        if self.xgb: parts.append(self._xgb(H))
        if self.lstm is not None: parts.append(self._lstm(H))
        return list(np.clip(np.mean(parts, axis=0), 0, None))
