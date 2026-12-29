"""SPEC "H": smallest threshold (step 0.1) at which an arm truly worth +2c, 7.4c noise a night, stays on for 170 nights in >= 90% of runs.
    python3.11 12_EXPLORATORY/learn_nightly_185/calibrate.py"""
import numpy as np

x = np.random.default_rng(185).normal(.02, .074, size=(10000, 170))
w, peak = np.zeros(10000), np.zeros(10000)
for t in range(170):
    w = np.maximum(0.0, w - 0.04 * x[:, t] / .074 ** 2)
    peak = np.maximum(peak, w)
h = next(k / 10 for k in range(1, 200) if (peak < k / 10).mean() >= .9)
print("H", h, "stayed on", round(float((peak < h).mean()), 4))
