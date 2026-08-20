# Crack Spread Study

Pre-registered mean-reversion study of the 3-2-1 crack spread (WTI crude vs
USGC gasoline and ULSD), 2010-2026, on EIA daily spot data.

## Question

Is the US refining margin mean-reverting, and would a simple, pre-committed
z-score rule have profited after costs - evaluated out-of-sample, exactly once?

## Method

- 16 years of daily EIA spot prices, pulled via the EIA API (`download.py`)
- Spread construction and regime chart (`spread.py`)
- Diagnostics on the 2010-2018 design period only (`measure.py`):
  ADF -3.79 (p = 0.003); half-life 44.9 trading days; pull strength
  regime-dependent (rolling estimate ~15-80 days, Hurricane Harvey visible)
- Trading rule, costs and accept/reject criteria frozen in
  `PREREGISTRATION.md` before any 2019+ data was examined (see commit history)
- Self-testing backtest with t+1-close execution and per-unit costs
  (`backtest.py`), run against the evaluation period once

## Result (verbatim log in `results_oos.txt`)

| Period            | Sharpe (after costs) | Max DD ($/bbl) | Trades | Hit % | Avg hold |
|-------------------|---------------------:|---------------:|-------:|------:|---------:|
| 2010-2018 (IS)    | 0.50                 | -20.77         | 44     | 72.7  | 16.8d    |
| 2019-present (OOS)| 0.77                 | -39.87         | 44     | 77.3  | 14.8d    |
| 2019-2021         | 1.16                 | -8.83          | 19     | 78.9  | 14.1d    |
| 2022-present      | 0.69                 | -39.87         | 25     | 76.0  | 15.3d    |

Verdict against the pre-registered criteria: **SUPPORTED**.

## Honest caveats

EIA spot indices proxy tradeable futures (roll and basis unmodelled); ~44
out-of-sample trades leave wide error bars on the Sharpe; reversion speed is
regime-dependent (Harvey 2017, the 2022 diesel dislocation); all parameters
were fixed a priori and deliberately never tuned.

## Reproduce

    python3 -m venv venv && source venv/bin/activate
    pip install pandas requests matplotlib statsmodels
    echo 'API_KEY = "your-eia-key"' > config.py   # free key: eia.gov/opendata
    python3 download.py && python3 spread.py && python3 measure.py && python3 backtest.py
