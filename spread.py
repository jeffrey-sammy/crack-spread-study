"""
Build the 3-2-1 crack spread from the downloaded CSVs and plot it.

Crack ($/bbl) = (2 * gasoline + 1 * ulsd - 3 * wti) / 3
Gasoline and diesel arrive in $/gallon; 42 gallons = 1 barrel.

Run:  python3 spread.py   (needs the data/ folder from download.py)
"""

import pandas as pd
import matplotlib.pyplot as plt

GALLONS_PER_BARREL = 42


def load(name):
    """Read one CSV from data/ and return its price column, date-indexed."""
    return pd.read_csv(f"data/{name}.csv", index_col="date", parse_dates=True)["value"]


wti = load("wti")                                  # already $/bbl
gasoline = load("gasoline") * GALLONS_PER_BARREL   # $/gal -> $/bbl
ulsd = load("ulsd") * GALLONS_PER_BARREL           # $/gal -> $/bbl

# Align the three series on shared dates; drop any day missing a leg
prices = pd.concat({"wti": wti, "gasoline": gasoline, "ulsd": ulsd}, axis=1).dropna()

# The line the whole project is about:
spread = (2 * prices["gasoline"] + prices["ulsd"] - 3 * prices["wti"]) / 3
spread.name = "crack_321"
spread.to_csv("data/spread.csv")

print(f"{len(spread)} days, {spread.index[0].date()} -> {spread.index[-1].date()}")
print(f"average: ${spread.mean():.2f}/bbl   min: ${spread.min():.2f}   max: ${spread.max():.2f}")
print(f"latest print: ${spread.iloc[-1]:.2f}/bbl on {spread.index[-1].date()}")

ax = spread.plot(figsize=(12, 5), title="3-2-1 crack spread (USGC products vs WTI), $/bbl")
ax.axhline(spread.mean(), color="grey", linestyle="--", linewidth=1)
plt.tight_layout()
plt.savefig("spread.png", dpi=150)
print("chart saved: spread.png")