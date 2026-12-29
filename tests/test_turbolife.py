"""Checks for the mistakes that make life-prediction models look better than they are."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import torch
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from data import COLS, SENSORS, WINDOW, Normaliser, split_engines, windows
from model import LifeNet, pinball


def fleet(engines=20, seed=0):
    rng = np.random.default_rng(seed); rows = []
    for e in range(engines):
        n = int(rng.integers(30, 120))
        d = pd.DataFrame(rng.normal(size=(n, len(COLS))), columns=COLS)
        d["o1"], d["o2"], d["o3"] = rng.choice([0, 10, 20, 25, 35, 42], n), rng.random(n), 100.0
        d["cycle"], d["engine"], d["subset"], d["rul"] = np.arange(1, n + 1), e, 1, np.arange(n)[::-1]
        rows.append(d)
    return pd.concat(rows, ignore_index=True)


def test_no_engine_is_shared_between_splits():
    d = fleet(); p = split_engines(d); used = sum(p.values(), [])
    assert len(used) == len(set(used)) == d["engine"].nunique()


def test_windows_never_contain_the_future():
    d = fleet(3); norm = Normaliser().fit(d)
    X, y, eng, cyc = windows(d, norm)
    changed = d.copy(); changed.loc[(changed.engine == 1) & (changed.cycle > 20), SENSORS] = 99
    X2 = windows(changed, norm)[0]
    past = (eng == 1) & (cyc <= 20)
    assert np.array_equal(X[past], X2[past]) and not np.array_equal(X, X2)


def test_mask_marks_padding_and_label_is_cycles_left():
    d = fleet(2); X, y, eng, cyc = windows(d, Normaliser().fit(d))
    assert np.array_equal(X[..., -1].sum(1), np.minimum(cyc, WINDOW))
    n = d.groupby("engine")["cycle"].max()
    assert np.array_equal(y, n.loc[eng].to_numpy() - cyc)


def test_quantiles_never_cross():
    p = LifeNet(16)(torch.cat([torch.randn(64, WINDOW, 15), torch.ones(64, WINDOW, 1)], -1))
    assert (p[:, 0] <= p[:, 1]).all() and (p[:, 1] <= p[:, 2]).all()


def test_pinball_is_smallest_at_the_true_quantiles():
    y = torch.linspace(0, 1, 10001); at = lambda q: pinball(torch.tensor(q).expand(len(y), 3), y)
    assert at([.05, .5, .95]) < at([.15, .5, .95]) and at([.05, .5, .95]) < at([.05, .6, .95])
