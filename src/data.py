"""NASA C-MAPSS loading. Splits are by engine, never by row, and every statistic is fitted on training engines only."""
from pathlib import Path
import numpy as np
import pandas as pd
from sklearn.cluster import KMeans

ROOT = Path(__file__).resolve().parents[1]
CAP, WINDOW = 125, 60
COLS = ["unit", "cycle", "o1", "o2", "o3"] + [f"s{i}" for i in range(1, 22)]
SENSORS = ["s2", "s3", "s4", "s7", "s8", "s9", "s11", "s12", "s13", "s14", "s15", "s17", "s20", "s21"]
SETS = [1, 2, 3, 4]


def read(kind, k):
    d = pd.read_csv(ROOT / "data" / f"{kind}_FD00{k}.txt", sep=r"\s+", header=None, names=COLS)
    d["engine"], d["subset"] = k * 1000 + d["unit"], k
    last = d.groupby("engine")["cycle"].transform("max")
    extra = 0
    if kind == "test":
        rul = np.loadtxt(ROOT / "data" / f"RUL_FD00{k}.txt")
        extra = rul[d["unit"].to_numpy() - 1]
    d["rul"] = last - d["cycle"] + extra
    return d


class Normaliser:
    """Flight condition changes sensor levels far more than wear does, so each sensor is scaled inside its regime."""

    def fit(self, d):
        self.km = KMeans(6, n_init=10, random_state=0).fit(self._ops(d))
        g = d[SENSORS].groupby(self.km.labels_)
        self.mean, self.std = g.mean().to_numpy(copy=True), g.std().to_numpy(copy=True)
        self.std[self.std < 1e-6] = 1
        return self

    @staticmethod
    def _ops(d):
        return d[["o1", "o2", "o3"]].to_numpy() / [42.0, 0.84, 100.0]

    def __call__(self, d):
        r = self.km.predict(self._ops(d))
        z = (d[SENSORS].to_numpy() - self.mean[r]) / self.std[r]
        age = d["cycle"].to_numpy()[:, None] / 200
        return np.clip(np.hstack([z, age]), -6, 6).astype(np.float32)


def split_engines(d, seed=0):
    """70% fit, 10% early stopping, 10% calibration, 10% maintenance policy, stratified by subset."""
    rng, parts = np.random.default_rng(seed), {k: [] for k in ("fit", "stop", "cal", "policy")}
    for _, g in d.groupby("subset"):
        e = rng.permutation(g["engine"].unique()); n = len(e)
        for k, a, b in (("fit", 0, .7), ("stop", .7, .8), ("cal", .8, .9), ("policy", .9, 1)):
            parts[k] += list(e[round(a * n):round(b * n)])
    return parts


def windows(d, norm, stride=1, last_only=False):
    """Left-padded windows with a mask channel, so short histories are usable from the first cycle."""
    X, y, eng, cyc = [], [], [], []
    for e, g in d.groupby("engine", sort=False):
        z = norm(g); n = len(g)
        z = np.vstack([np.zeros((WINDOW - 1, z.shape[1]), np.float32), z])
        m = np.concatenate([np.zeros(WINDOW - 1, np.float32), np.ones(n, np.float32)])[:, None]
        z = np.hstack([z, m])
        ends = [n - 1] if last_only else range((n - 1) % stride, n, stride)
        for t in ends:
            X.append(z[t:t + WINDOW]); y.append(g["rul"].iloc[t]); eng.append(e); cyc.append(g["cycle"].iloc[t])
    return np.stack(X), np.array(y, np.float32), np.array(eng), np.array(cyc)
