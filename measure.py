"""
Measure mean reversion in the crack spread - DESIGN PERIOD ONLY (2010-2018).

Two questions:
  1. Is the spread tethered to an average at all?   (ADF test)
  2. How fast does a stretch decay?                 (half-life via AR(1))

Run:  python3 measure.py   (needs data/spread.csv from spread.py)
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller

IS_END = "2018-12-31"   # design period ends here; 2019+ stays untouched until the final run
ROLL_WINDOW = 504       # ~2 trading years, for the stability check

spread = pd.read_csv("data/spread.csv", index_col="date", parse_dates=True)["crack_321"]
is_spread = spread.loc[:IS_END]
print(f"design period: {is_spread.index[0].date()} -> {is_spread.index[-1].date()}"
      f"  ({len(is_spread)} days)\n")

# --- 1. ADF: does the series wander forever, or return home? ---
stat, pvalue, *_ = adfuller(is_spread, autolag="AIC")
print(f"ADF statistic: {stat:.2f}   p-value: {pvalue:.4f}")
print("reading: p below 0.05 = 'wanders forever' is rejected;")
print("the series behaves as if tethered to an average.\n")

# --- 2. Half-life: regress today's CHANGE on yesterday's LEVEL ---
change = is_spread.diff().dropna()
lag = is_spread.shift(1).loc[change.index]
model = sm.OLS(change, sm.add_constant(lag)).fit()
b = model.params.iloc[1]
half_life = -np.log(2) / np.log(1 + b)
print(f"pull per day (slope b): {b:.4f}   (negative = pulled back toward the mean)")
print(f"half-life: {half_life:.1f} trading days")
print("reading: a $10 stretch typically decays to $5 in about that many days.\n")

# --- 3. Stability: the same slope, re-measured in a rolling 2-year window ---
cov = change.rolling(ROLL_WINDOW).cov(lag)
var = lag.rolling(ROLL_WINDOW).var()
b_roll = cov / var
hl_roll = pd.Series(np.where((b_roll < 0) & (b_roll > -1),
                             -np.log(2) / np.log(1 + b_roll), np.nan),
                    index=b_roll.index)
ax = hl_roll.plot(figsize=(12, 4),
                  title="Rolling 2-year half-life, design period (trading days)")
ax.axhline(half_life, color="grey", linestyle="--", linewidth=1)
plt.tight_layout()
plt.savefig("halflife.png", dpi=150)
print("rolling chart saved: halflife.png")
print("if that line wobbles a lot, the pull's strength is unstable - a finding, not a nuisance.")