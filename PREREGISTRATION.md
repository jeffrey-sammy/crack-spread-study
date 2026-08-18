# Pre-registration - 3-2-1 crack spread mean-reversion study

Frozen before any evaluation-period data was examined. No parameter
was tuned on any data; all values below were fixed a priori.

## Data
- EIA daily spot prices: WTI Cushing (RWTC), USGC conventional
  gasoline (EER_EPMRU_PF4_RGC_DPG), USGC ULSD (EER_EPD2DXL0_PF4_RGC_DPG)
- Spread: (2*gasoline + 1*ulsd - 3*wti) / 3, products converted at 42 gal/bbl
- Design period: 2010-01-01 to 2018-12-31 (all diagnostics run here)
- Evaluation period: 2019-01-01 to present - processed ONCE with the
  rules below; results reported regardless of outcome

## Trading rule (fixed a priori, untuned)
- Signal: z = (spread - 60d rolling mean) / 60d rolling std
- Enter long crack when z < -2; enter short crack when z > +2
- Exit to flat when |z| < 0.5
- One position at a time, fixed size of one spread unit
- Execution: signal from day t close, position changes at day t+1 close
- Costs: $0.035 per barrel per unit of position change
  (= $0.07/bbl per round trip)

## Metrics to report
Annualised Sharpe after costs, max drawdown, number of trades, hit
rate, average holding period - in-sample and out-of-sample, plus
subperiods 2019-2021 and 2022-present.

## Accept/reject criteria (fixed now)
"Supported" only if BOTH hold out-of-sample:
1. OOS annualised Sharpe after costs > 0.3
2. OOS Sharpe >= 0.5 x IS Sharpe
Any other outcome = "not supported", reported identically.

## Limitations logged before evaluation
EIA spot indices proxy tradeable futures (basis and roll ignored);
pull speed is regime-dependent (rolling half-life ~15-80 days, with
a Harvey-2017 spike); the 60d window is the same order as the
measured 44.9d half-life - noted, deliberately untuned; the
2020-04-20 negative-WTI print is retained, not cleaned.
