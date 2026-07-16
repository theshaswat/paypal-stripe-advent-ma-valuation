# Market data inputs

`market_inputs_2026-07-16.csv` collects every macro/market input the model uses, with the
source and where each feeds in. All values are a **2026-07-16 snapshot** — same boundary
date as the comps pull and the price data.

Three of these are assumptions rather than observations, and are flagged as such in the
`source` column: the 4.5% equity risk premium (long-run U.S. convention), the 4.5% pre-tax
cost of debt (no PayPal new-issue print at this size exists to observe), and the 0.5%
company-specific premium (judgment on standalone execution and regulatory overhang; the
DCF sensitivity grid in `outputs/tables/` shows what the valuation does without it).

These values are mirrored as constants in `model/build_model.py` — the script is the
source of truth for computation; this file documents provenance. If an input changes,
update both, re-run the model, then rebuild the memo/deck.

Cross-checks against the rest of the repo:

- `beta`, price, market cap, 52-week range: consistent with the market-data section of
  `data/raw/sec_filings/paypal_financials_fy23_25_q126.md`.
- `pypl_total_debt` ($11.6B): PayPal's own stated figure (see the debt/cash note in the
  SEC-filings pull for why this differs from third-party aggregator figures).
- `eurusd` (1.1435): the rate used to convert Adyen's EUR figures in
  `data/external/comps/trading_comps_2026-07-16.csv`.
