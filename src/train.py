"""Train an ensemble, calibrate its intervals, test on the official NASA test engines. Writes results/summary.json."""
import json, sys, time
import numpy as np
import pandas as pd
import torch
from sklearn.ensemble import HistGradientBoostingRegressor
from data import CAP, ROOT, SETS, Normaliser, read, split_engines, windows
from model import LifeNet, pinball

SEEDS, EPOCHS, SCALE = (0, 1, 2), 14, float(CAP)
torch.set_num_threads(2)


def predict(models, X):
    with torch.no_grad():
        p = [torch.cat([m(torch.from_numpy(b)) for b in np.array_split(X, max(1, len(X) // 2048))]).numpy() for m in models]
    return np.clip(np.mean(p, 0) * SCALE, 0, CAP)


def fit(X, y, Xs, ys, seed):
    torch.manual_seed(seed); rng = np.random.default_rng(seed)
    m = LifeNet(X.shape[2]); opt = torch.optim.AdamW(m.parameters(), 2e-3, weight_decay=1e-2)
    steps = EPOCHS * (len(X) // 256); sched = torch.optim.lr_scheduler.OneCycleLR(opt, 4e-3, steps + 1)
    best, keep = 1e9, None
    for ep in range(EPOCHS):
        m.train()
        for i in np.array_split(rng.permutation(len(X)), len(X) // 256):
            loss = pinball(m(torch.from_numpy(X[i])), torch.from_numpy(y[i]))
            opt.zero_grad(); loss.backward(); nn_clip(m); opt.step(); sched.step()
        m.eval(); p = predict([m], Xs); v = float(np.sqrt(np.mean((p[:, 1] - ys) ** 2)))
        if v < best: best, keep = v, {k: t.clone() for k, t in m.state_dict().items()}
        print(f"seed {seed} epoch {ep + 1} stop-set RMSE {v:.2f}", flush=True)
    m.load_state_dict(keep); m.eval()
    return m


def nn_clip(m): torch.nn.utils.clip_grad_norm_(m.parameters(), 1.0)


def rmse(p, y): return float(np.sqrt(np.mean((p - y) ** 2)))


def nasa(p, y):
    d = p - y
    return float(np.sum(np.where(d < 0, np.exp(-d / 13) - 1, np.exp(d / 10) - 1)))


def table(X):
    """Hand-made window features for the gradient boosting baseline."""
    m = X[..., -1:]; n = m.sum(1); v = X[..., :-1]
    mean = (v * m).sum(1) / n; last = v[:, -5:].mean(1); std = np.sqrt((((v - mean[:, None]) * m) ** 2).sum(1) / n)
    return np.hstack([mean, last, std, last - mean, n])


def main():
    t0 = time.time()
    train, test = pd.concat([read("train", k) for k in SETS]), pd.concat([read("test", k) for k in SETS])
    parts = split_engines(train); pick = lambda k: train[train["engine"].isin(parts[k])]
    norm = Normaliser().fit(pick("fit"))
    W = {k: windows(pick(k), norm, 3 if k in ("fit", "stop") else 1) for k in parts}
    Wt = windows(test, norm, last_only=True)
    cap = lambda y: np.minimum(y, CAP)
    X, y = W["fit"][0], cap(W["fit"][1])
    print("windows", X.shape, flush=True)
    path = lambda s: ROOT / f"results/lifenet_{s}.pt"
    if "--eval" in sys.argv:                               # reuse the saved weights
        models = [LifeNet(X.shape[2]) for _ in SEEDS]
        for s, m in zip(SEEDS, models): m.load_state_dict(torch.load(path(s), weights_only=True)); m.eval()
    else:
        models = [fit(X, (y / SCALE).astype(np.float32), W["stop"][0], cap(W["stop"][1]), s) for s in SEEDS]
        for s, m in zip(SEEDS, models): torch.save(m.state_dict(), path(s))

    # Conformal step. One random moment per calibration engine keeps the scores exchangeable with the test set,
    # where NASA also cuts each engine at a single moment. Averaged over many draws for stability.
    P, yc, ec = predict(models, W["cal"][0]), cap(W["cal"][1]), W["cal"][2]
    score = np.maximum(P[:, 0] - yc, yc - P[:, 2]); rng = np.random.default_rng(0); qs = []
    groups = [np.flatnonzero(ec == e) for e in np.unique(ec)]
    # NASA's test engines are cut before failure at varied lives; draw uniformly over each engine's life.
    level = min(1, np.ceil((len(groups) + 1) * .9) / len(groups))
    for _ in range(500): qs.append(np.quantile([score[rng.choice(g)] for g in groups], level, method="higher"))
    q = float(np.mean(qs))

    gb = HistGradientBoostingRegressor(max_iter=300, learning_rate=.06, max_leaf_nodes=31, random_state=0).fit(table(X), y)
    Pt, yt, sub = predict(models, Wt[0]), cap(Wt[1]), Wt[2] // 1000
    g = np.clip(gb.predict(table(Wt[0])), 0, CAP)
    lo, hi = np.clip(Pt[:, 0] - q, 0, CAP), np.clip(Pt[:, 2] + q, 0, CAP)
    inside = (yt >= lo) & (yt <= hi); raw = (yt >= Pt[:, 0]) & (yt <= Pt[:, 2])
    R = dict(params=sum(p.numel() for p in models[0].parameters()), windows=len(X), engines_train=len(np.unique(train.engine)), engines_test=len(yt), rows=len(train) + len(test), conformal_shift=q)
    R["test"] = [dict(subset=f"FD00{k}", engines=int((sub == k).sum()), rmse=rmse(Pt[sub == k, 1], yt[sub == k]), nasa=nasa(Pt[sub == k, 1], yt[sub == k]), gb_rmse=rmse(g[sub == k], yt[sub == k]), gb_nasa=nasa(g[sub == k], yt[sub == k]),
                      single_rmse=float(np.mean([rmse(predict([m], Wt[0])[sub == k, 1], yt[sub == k]) for m in models])), coverage=float(inside[sub == k].mean())) for k in SETS]
    R["overall"] = dict(rmse=rmse(Pt[:, 1], yt), gb_rmse=rmse(g, yt), mean_rmse=rmse(np.full(len(yt), y.mean()), yt), nasa=nasa(Pt[:, 1], yt), gb_nasa=nasa(g, yt), coverage=float(inside.mean()), coverage_raw=float(raw.mean()), width=float((hi - lo).mean()), below=float((yt < lo).mean()))
    R["bands"] = [dict(band=n, engines=int(b.sum()), rmse=rmse(Pt[b, 1], yt[b]), coverage=float(inside[b].mean()), width=float((hi - lo)[b].mean())) for n, b in (("0–30", yt <= 30), ("31–80", (yt > 30) & (yt <= 80)), ("81–125", yt > 80))]
    R["scatter"] = [[int(a), round(float(b), 1), round(float(c), 1), round(float(d), 1), int(s)] for a, b, c, d, s in zip(yt, Pt[:, 1], lo, hi, sub)]

    # Maintenance decision on engines run to failure that no model or calibration step has seen.
    Pp, yp, ep = predict(models, W["policy"][0]), W["policy"][1], W["policy"][2]
    life = {e: int((ep == e).sum()) for e in np.unique(ep)}
    fitlife = pick("fit").groupby("engine")["cycle"].max()
    def policy(signal, horizon):
        failed, wasted, used = 0, [], []
        for e, n in life.items():
            i = np.flatnonzero(ep == e); hit = np.flatnonzero(signal[i] <= horizon)
            left = yp[i][hit[0]] if len(hit) else -1
            if left < LEAD: failed += 1
            else: wasted.append(float(left)); used.append(1 - left / n)
        return dict(failures=failed, engines=len(life), wasted=float(np.mean(wasted)) if wasted else None, life_used=float(np.mean(used)) if used else None)
    LEAD = 10                                              # cycles needed to plan and do the repair
    cyc = W["policy"][3]
    fixed = int(np.quantile(fitlife, .05)) - LEAD
    R["policy"] = [dict(name="Fixed schedule", rule=f"every {fixed} cycles", **policy(-cyc.astype(float), -fixed)),
                   dict(name="Point forecast", rule="median ≤ 10", **policy(Pp[:, 1], LEAD)),
                   dict(name="Point forecast + margin", rule="median ≤ 20", **policy(Pp[:, 1], 2 * LEAD)),
                   dict(name="Lower bound", rule="lower bound ≤ 10", **policy(np.clip(Pp[:, 0] - q, 0, None), LEAD))]
    R["tracks"] = []
    for k in SETS:
        e = [e for e in life if e // 1000 == k][0]; i = np.flatnonzero(ep == e)
        R["tracks"].append(dict(subset=f"FD00{k}", engine=int(e % 1000), cycle=W["policy"][3][i].tolist(), true=np.minimum(yp[i], CAP).astype(int).tolist(), mid=np.round(Pp[i, 1], 1).tolist(), lo=np.round(np.clip(Pp[i, 0] - q, 0, CAP), 1).tolist(), hi=np.round(np.clip(Pp[i, 2] + q, 0, CAP), 1).tolist()))
    R["sweep"] = {n: [dict(limit=h, **policy(v, h)) for h in range(4, 41, 2)] for n, v in (("median", Pp[:, 1]), ("lower", np.clip(Pp[:, 0] - q, 0, None)))}
    print(f"{(time.time() - t0) / 60:.1f} minutes")
    (ROOT / "results/summary.json").write_text(json.dumps(R))
    print(json.dumps({k: v for k, v in R.items() if k not in ("scatter", "tracks", "sweep")}, indent=1))


if __name__ == "__main__":
    main()
