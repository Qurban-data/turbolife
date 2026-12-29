"""Writes data.js for the dashboard from the saved model and results/summary.json. Run after train.py."""
import json
import numpy as np
import pandas as pd
import torch
from data import CAP, ROOT, SENSORS, SETS, Normaliser, read, split_engines, windows
from model import LifeNet
from train import SEEDS, predict

NAMES = dict(s2="T24", s3="T30", s4="T50", s7="P30", s8="Nf", s9="Nc", s11="Ps30", s12="phi", s13="NRf", s14="NRc", s15="BPR", s17="htBleed", s20="W31", s21="W32")
R = json.loads((ROOT / "results/summary.json").read_text())
train = pd.concat([read("train", k) for k in SETS])
parts = split_engines(train); pick = lambda k: train[train["engine"].isin(parts[k])]
norm = Normaliser().fit(pick("fit"))
pol = pick("policy"); X, y, eng, _ = windows(pol, norm)
models = [LifeNet(X.shape[2]) for _ in SEEDS]
for s, m in zip(SEEDS, models): m.load_state_dict(torch.load(ROOT / f"results/lifenet_{s}.pt", weights_only=True)); m.eval()
P = predict(models, X); lower = np.clip(P[:, 0] - R["conformal_shift"], 0, None)

# For every engine and every limit: true cycles left when the rule first asks for a repair (-1 = never asked).
limits = list(range(4, 41)); fleet = []
for e in np.unique(eng):
    i = np.flatnonzero(eng == e)
    first = lambda v: [int(y[i][h[0]]) if len(h := np.flatnonzero(v[i] <= L)) else -1 for L in limits]
    fleet.append(dict(id=f"FD00{e // 1000} · {e % 1000}", life=len(i), median=first(P[:, 1]), lower=first(lower)))

# Sensor drift: smoothed z-score inside the flight condition, measured from the engine's own first 20 cycles.
tracks = []
for t in R["tracks"]:
    g = pol[pol["engine"] == int(t["subset"][-1]) * 1000 + t["engine"]]
    z = pd.DataFrame(norm(g)[:, :len(SENSORS)]).rolling(12, min_periods=1).mean().to_numpy()
    z = z - z[:20].mean(0)
    tracks.append({**{k: v for k, v in t.items() if k != "cycle"}, "drift": {NAMES[s]: np.round(z[:, j], 2).tolist() for j, s in enumerate(SENSORS)}})
out = dict(tracks=tracks, limits=limits, fleet=fleet, test=R["test"], overall=R["overall"], bands=R["bands"], scatter=R["scatter"], n_test=R["engines_test"])
(ROOT / "data.js").write_text("window.D=" + json.dumps(out, separators=(",", ":")).replace("NaN", "null") + ";\n")
for k in ("median", "lower"):
    print(k, [(L, sum(f[k][j] < 10 for f in fleet)) for j, L in enumerate(limits) if L % 2 == 0][:10])
for t in tracks: print(t["subset"], t["engine"], len(t["mid"]), {k: v[-1] for k, v in t["drift"].items()})
