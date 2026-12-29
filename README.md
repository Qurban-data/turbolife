# TurboLife

Deep learning forecast of how many cycles a jet engine has left, with a tested range around every forecast. PyTorch, NASA C-MAPSS data.

**Live dashboard:** https://qurban-data.github.io/turbolife/

[![Live engine](og-1.png)](https://qurban-data.github.io/turbolife/)

| [![Accuracy](og-2.png)](https://qurban-data.github.io/turbolife/accuracy.html) | [![Repair planner](og-3.png)](https://qurban-data.github.io/turbolife/repair.html) |
|---|---|
| Accuracy | Repair planner |

## Results on the 707 official test engines

| Set | Engines | RMSE | Gradient boosting RMSE | NASA score | Boosting NASA score | Truth inside 90% range |
|---|---|---|---|---|---|---|
| FD001 | 100 | **11.2** | 12.1 | 255 | 252 | 91% |
| FD002 | 259 | **11.4** | 12.7 | 623 | 680 | 92% |
| FD003 | 100 | **10.3** | 11.6 | 209 | 271 | 92% |
| FD004 | 248 | **11.0** | 12.7 | 752 | 941 | 94% |
| All | 707 | **11.1** | 12.4 | 1840 | 2144 | 93% |

Lower is better for RMSE and the NASA score. On FD001 gradient boosting has a slightly better NASA score.

## Does the range change a decision?

71 engines kept out of training and calibration, with 10 cycles needed to plan a repair:

| Repair rule | Too late | Cycles unused |
|---|---|---|
| Fixed schedule (every 139 cycles) | 7 of 71 | 98 |
| Point forecast (median ≤ 10) | 45 of 71 | 17 |
| Point forecast + margin (median ≤ 20) | 0 of 71 | 21 |
| Lower bound (lower bound ≤ 10) | 0 of 71 | 19 |

A margin tuned on the plain forecast (18 cycles) matches the lower bound. The bound gets there without tuning.

## Method

- **Network:** dilated temporal convolutions and attention pooling over 60 cycles, 63,716 parameters, 3 seeds averaged
- **Output:** 5%, 50% and 95% quantiles trained with pinball loss, built so they cannot cross
- **Conformal calibration** on separate engines, one random moment per engine to match how the test set is cut
- **Regime scaling:** sensors are scaled inside each of six flight conditions
- **Split by engine:** 70% fitting, 10% early stopping, 10% calibration, 10% repair rules
- **Tests** for leaks between engines, windows that contain the future, padding, and crossing quantiles

## Run

```bash
pip install -r requirements.txt
./get_data.sh
python src/train.py          # about 14 minutes on 2 CPU cores
python src/train.py --eval   # reuse the saved weights
python src/export.py && python build_page.py
python -m pytest tests
```

## Limits

The data is simulated by NASA, not taken from real flights. Life is capped at 125 cycles in training and testing, so scores are not comparable with uncapped results. Zero late repairs in 71 engines does not mean zero risk.

Data: A. Saxena and K. Goebel, Turbofan Engine Degradation Simulation Data Set, NASA Ames (2008).
