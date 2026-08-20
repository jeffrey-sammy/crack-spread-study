"""
Backtest of the pre-registered crack-spread mean-reversion rule.
All parameters are FROZEN in PREREGISTRATION.md - nothing here is tuned.

EVALUATE_OOS = False -> self-tests + design period (2010-2018) only.
EVALUATE_OOS = True  -> the single out-of-sample evaluation run.

Run:  python3 backtest.py
"""

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

# --- frozen parameters (see PREREGISTRATION.md) ---
WINDOW = 60            # rolling days for the z-score
ENTRY_Z = 2.0          # enter when stretched beyond 2 sigma
EXIT_Z = 0.5           # exit once back inside 0.5 sigma
COST = 0.035           # $/bbl per unit of position change ($0.07 round trip)
IS_END = "2018-12-31"  # design period ends here
EVALUATE_OOS = True   # flip to True ONLY for the one evaluation run


def desired_positions(z):
    """State machine: +1 long crack, -1 short crack, 0 flat."""
    desired = pd.Series(0.0, index=z.index)
    position = 0.0
    for t, zt in z.items():
        if pd.isna(zt):
            desired[t] = position
            continue
        if position == 0.0:
            if zt < -ENTRY_Z:
                position = 1.0        # margin unusually thin -> bet on recovery
            elif zt > ENTRY_Z:
                position = -1.0       # margin unusually fat -> bet on fall
        elif abs(zt) < EXIT_Z:
            position = 0.0            # stretch has closed -> go flat
        desired[t] = position
    return desired


def run_engine(spread, desired):
    """Signal day t -> executed at day t+1 close. Daily PnL minus costs."""
    pos = desired.shift(1).fillna(0.0)         # position after each day's close
    held_into_day = pos.shift(1).fillna(0.0)   # what we carried through each day
    gross = held_into_day * spread.diff().fillna(0.0)
    cost = COST * pos.diff().abs().fillna(0.0)
    return pos, gross - cost


def report(pnl, pos, label):
    """Print the pre-registered metrics for one date window."""
    sharpe = np.sqrt(252) * pnl.mean() / pnl.std() if pnl.std() > 0 else float("nan")
    equity = pnl.cumsum()
    max_dd = (equity - equity.cummax()).min()
    in_pos = pos != 0
    entries = in_pos & ~in_pos.shift(1, fill_value=False)
    active = in_pos | in_pos.shift(1, fill_value=False)   # incl. exit day (its cost)
    trade_pnl = pnl.groupby(entries.cumsum().where(active)).sum()
    n = int(entries.sum())
    hit = float((trade_pnl > 0).mean()) if n else float("nan")
    hold = float(in_pos.groupby(entries.cumsum().where(in_pos)).size().mean()) if n else float("nan")
    print(f"{label:<22} {len(pnl):>5}d  Sharpe {sharpe:>6.2f}  maxDD {max_dd:>7.2f} $/bbl"
          f"  trades {n:>3}  hit {hit:>6.1%}  avg hold {hold:>5.1f}d")
    return sharpe


def self_test():
    """Two hand-computed cases must pass before real data is touched."""
    s = pd.Series([10.0, 12.0, 11.0, 14.0])
    d = pd.Series([0.0, 1.0, 1.0, 0.0])
    _, net = run_engine(s, d)
    assert abs(net.sum() - 2.965) < 1e-9, f"engine wrong: {net.sum()}"
    z = pd.Series([np.nan, -2.5, -1.0, -0.3, 2.5, 0.2])
    want = [0.0, 1.0, 1.0, 0.0, -1.0, 0.0]
    got = desired_positions(z).tolist()
    assert got == want, f"state machine wrong: {got}"
    print("SELF-TEST PASS: engine and state machine match hand-computed answers")


if __name__ == "__main__":
    self_test()
    spread = pd.read_csv("data/spread.csv", index_col="date", parse_dates=True)["crack_321"]
    # rolling stats only ever look backwards, so computing z over the full
    # series leaks nothing; early-2019 windows legitimately use late-2018 data
    z = (spread - spread.rolling(WINDOW).mean()) / spread.rolling(WINDOW).std()
    pos, pnl = run_engine(spread, desired_positions(z))

    print("\n--- design period (in-sample) ---")
    is_sharpe = report(pnl.loc[:IS_END], pos.loc[:IS_END], "2010-2018 (IS)")

    if not EVALUATE_OOS:
        cum = pnl.loc[:IS_END].cumsum()
        plt.figure(figsize=(12, 4)); plt.plot(cum.index, cum.values)
        plt.title("Equity, $/bbl per spread unit - design period")
        plt.tight_layout(); plt.savefig("equity.png", dpi=150)
        print("equity chart saved: equity.png")
        print("\nOOS locked. Flip EVALUATE_OOS to True only for the single evaluation run.")
    else:
        print("\n--- the ONE evaluation run (reported regardless of outcome) ---")
        oos_sharpe = report(pnl.loc["2019":], pos.loc["2019":], "2019-present (OOS)")
        report(pnl.loc["2019":"2021"], pos.loc["2019":"2021"], "2019-2021")
        report(pnl.loc["2022":], pos.loc["2022":], "2022-present")
        ok = (oos_sharpe > 0.3) and (oos_sharpe >= 0.5 * is_sharpe)
        print("\nverdict vs pre-registered criteria:", "SUPPORTED" if ok else "NOT SUPPORTED")
        cum = pnl.cumsum()
        plt.figure(figsize=(12, 4)); plt.plot(cum.index, cum.values)
        plt.axvline(pd.Timestamp("2019-01-01"), color="grey", linestyle="--")
        plt.title("Equity, $/bbl per spread unit - full history")
        plt.tight_layout(); plt.savefig("equity.png", dpi=150)
        print("equity chart saved: equity.png")
