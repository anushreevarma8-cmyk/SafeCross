"""Train the XGBoost (3 horizons) and LSTM forecasters.

  python train_models.py --synthetic           # demo data (no logs needed)
  python train_models.py --csv data/density_log.csv   # logs written by engine.py
Train on a laptop/PC, copy the 'models/' folder to the Pi.
"""
import argparse
import os
import numpy as np
from predictor import HORIZONS, LSTM_STEPS, LSTM_OUT, MAX_DENSITY, features


def synthetic(n=6000, seed=0):
    rng = np.random.default_rng(seed)
    t = np.arange(n)
    base = 4 + 3 * np.sin(2 * np.pi * t / 600) + 2.5 * (np.sin(2 * np.pi * t / 45) > 0.6)   # platoons
    dens = np.clip(rng.poisson(np.clip(base, 0.2, None)) + rng.normal(0, .5, n), 0, MAX_DENSITY)
    spd = np.clip(40 - 2.2 * dens + rng.normal(0, 3, n), 3, 60)
    hour = (7 + t / 3600 * 24 / 24 * 3) % 24
    return dens, spd, hour


def load_csv(path):
    a = np.loadtxt(path, delimiter=",", usecols=(1, 2, 3))
    return a[:, 0], a[:, 1], a[:, 2]


def xgb_dataset(d, s, hr, h):
    X, y = [], []
    for i in range(6, len(d) - h):
        X.append(features(d[i - 6:i], s[i - 1], hr[i] / 24)[0]); y.append(d[i + h - 1])
    return np.array(X), np.array(y)


def lstm_dataset(d):
    X, y = [], []
    for i in range(LSTM_STEPS, len(d) - LSTM_OUT):
        X.append(d[i - LSTM_STEPS:i] / MAX_DENSITY); y.append(d[i:i + LSTM_OUT] / MAX_DENSITY)
    return np.array(X)[..., None], np.array(y)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--synthetic", action="store_true"); ap.add_argument("--csv")
    ap.add_argument("--no-lstm", action="store_true"); ap.add_argument("--out", default="models")
    a = ap.parse_args()
    d, s, hr = synthetic() if a.synthetic or not a.csv else load_csv(a.csv)
    os.makedirs(a.out, exist_ok=True)

    import xgboost as xgb
    for h in HORIZONS:
        X, y = xgb_dataset(d, s, hr, h); k = int(len(X) * .8)
        m = xgb.XGBRegressor(n_estimators=200, max_depth=4, learning_rate=.08, subsample=.9)
        m.fit(X[:k], y[:k])
        mae = np.abs(m.predict(X[k:]) - y[k:]).mean()
        m.save_model(os.path.join(a.out, f"xgb_h{h}.json"))
        print(f"XGBoost +{h:>2}s  MAE {mae:.2f} vehicles/10 s")

    if not a.no_lstm:
        from tensorflow import keras
        X, y = lstm_dataset(d); k = int(len(X) * .8)
        net = keras.Sequential([keras.layers.Input((LSTM_STEPS, 1)), keras.layers.LSTM(32), keras.layers.Dense(LSTM_OUT)])
        net.compile("adam", "mae"); net.fit(X[:k], y[:k], epochs=8, batch_size=64, validation_data=(X[k:], y[k:]), verbose=2)
        net.save(os.path.join(a.out, "lstm.keras")); print("LSTM saved")


if __name__ == "__main__":
    main()
