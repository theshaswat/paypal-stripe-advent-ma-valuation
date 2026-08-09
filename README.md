[![verify](https://github.com/theshaswat/paypal-stripe-advent-ma-valuation/actions/workflows/verify.yml/badge.svg)](https://github.com/theshaswat/paypal-stripe-advent-ma-valuation/actions/workflows/verify.yml)

# PayPal — Fairness Valuation vs. the Reported Stripe/Advent Bid

> **Is $60.50/share a fair price for PayPal?** No. Three independent methods — DCF, trading
> comps, precedent transactions — put standalone fair value at **$65–$94**; the reported offer
> sits below the floor of all three. Making the base case agree with $60.50 requires a 13.4%
> discount rate; justifying the $47.37 pre-news price requires ~17%. Full model, memo, and
> board deck below — built in the 48 hours after Reuters broke the story.

Status: live situation, unconfirmed deal terms. Last updated 2026-07-17 (market data as of 2026-07-16).

## Finding

On standalone fundamentals, the reported $60.50/share offer sits below the low end of all
three valuation methods used here. DCF bear case is $73.85, trading comps (ex-Block peer set)
imply $76.69, and the precedent-transactions floor is $64.88 — each above the offer. For the
base-case DCF to converge on $60.50, the discount rate would need to rise from the calculated
9.67% WACC to roughly 13.4%, a jump not obviously justified by PayPal's investment-grade
balance sheet. A reverse DCF on the $47.37 pre-news close makes the same point from the other
side: that price implies a ~16.9% discount rate, five years of −11.6% annual revenue decline,
or a terminal margin of ~8% — none consistent with reported results or guidance, which reads
the pre-news price as a sentiment floor rather than an intrinsic-value anchor. Read in
isolation, the numbers argue the offer undervalues the company. That
conclusion has to be weighted against the risk items in the Limitations section below — the
deal terms themselves are unconfirmed, and the situation could change materially before this
analysis is stale.

## The question

Reuters reported on 2026-07-14 that Stripe and Advent International submitted a $60.50/share,
all-cash offer for PayPal (~$53B equity value, ~28% premium to the pre-news close). PayPal has
not confirmed, rejected, or commented publicly as of 2026-07-16; the board is reported to meet
around 2026-07-20. This repo asks a narrow question: is $60.50/share a fair price for PayPal on
a standalone basis, independent of whatever this specific buyer group is willing or able to pay?

Deal facts, sourcing, and caveats are in `data/raw/deal_news/deal_timeline_and_terms.md`.

## Key findings

| Method | Implied value / share | vs. $60.50 offer |
|---|---|---|
| DCF — bear case | $73.85 | +22% |
| DCF — base case | $93.65 | +55% |
| DCF — bull case | $110.93 | +83% |
| Trading comps, EV/EBITDA (ex-Block peer set) | $76.69 | +27% |
| Trading comps, EV/EBITDA (all-peer set, incl. Block) | $89.24 | +48% |
| Precedent transactions, EV/EBITDA (low) | $64.88 | +7% |
| Precedent transactions, EV/EBITDA (high) | $76.69 | +27% |
| Reported offer | $60.50 | — |
| Current price (2026-07-16) | $57.36 | -5% |
| Unaffected price (2026-07-14, pre-news close) | $47.37 | -22% |

WACC used in the DCF: 9.67% (cost of equity 11.07% — CAPM plus a 50bp company-specific premium,
not CAPM alone — after-tax cost of debt 3.6%, ~81/19 E/D weighting off market cap). Full
assumption set and per-scenario projections are in `data/final/valuation_outputs.json`.

The market is not pricing full deal certainty: the stock trades at $57.36, about 5% below the
offer, reflecting regulatory and completion risk rather than doubt about whether $60.50 is a
full price.

## Methodology

Three independent approaches, triangulated into a football field (`outputs/charts/football_field.png`):

- **DCF.** Five-year FCF projection off FY2025 actuals (non-GAAP operating margin base, 20%
  tax rate, capex/D&A as a percent of revenue), three growth/margin scenarios (bear/base/bull),
  discounted at a CAPM-derived WACC with a Gordon-growth terminal value. An exit-multiple
  cross-check (9.0x terminal EV/EBITDA) is run against the base case. Full sensitivity grid
  (WACC x terminal growth) in `outputs/tables/dcf_sensitivity_wacc_terminal_growth.csv`.
  A reverse DCF solves for what the $47.37 unaffected price implies, one lever at a time
  (`outputs/tables/reverse_dcf_unaffected_price.csv`).
- **Trading comps.** EV/EBITDA and EV/Revenue multiples for four public payments peers (Block,
  Fiserv, Global Payments, Adyen), median-applied to PayPal's TTM EBITDA. Shown both with and
  without Block, since Block trades at a peer-set-distorting premium. EV/Revenue multiples are
  reported for reference only and excluded from the primary range — PayPal's EBITDA margin is
  materially below every peer in the set, so revenue multiples don't transfer cleanly.
- **Precedent transactions.** EV/EBITDA multiples from four recent payments-sector deals
  (Nuvei/Advent, Worldpay/GTCR, EVO/Global Payments, Worldpay/Global Payments), bracketed
  8.5x-10.1x for a healthy-growth target and applied to PayPal's TTM EBITDA. The Nuvei deal
  (14.0x) is shown as a reference point only — it was priced off a distressed, post-selloff
  EBITDA base and isn't directly transplantable to PayPal's profile.
- **Sources & uses.** A reconstruction of the reported financing structure (~$50B debt, ~$17B
  sponsor/strategic equity) against the reported $60.50 purchase price, PayPal's existing debt
  refinancing, and an assumed 1% transaction-fee load — a solvency sanity check, not a
  disclosed structure.

All company financials are sourced from PayPal's SEC filings (10-K FY2023-FY2025, 10-Q Q1
2026); market data and peer comps from stockanalysis.com (2026-07-16 snapshot); deal terms
from Reuters reporting as republished across financial press (2026-07-14/15).

## Project structure

```
data/
  raw/               source documents as pulled — SEC filings, deal news, earnings releases
  processed/         cleaned historicals (paypal_historicals.csv)
  external/          third-party inputs — trading comps, precedent deals, market data
  final/             computed model outputs (JSON + CSV) consumed by notebooks and charts
model/
  build_model.py     single script: loads data, runs DCF/comps/precedent/sources-uses, writes
                      data/final, outputs/tables, outputs/charts
notebooks/           01-06, walk through the analysis in the order below
outputs/
  charts/            PNG charts (300 DPI) generated by build_model.py
  tables/            supporting CSV tables (e.g. DCF sensitivity grid)
reports/             narrative writeups
presentation/        slide/summary materials
```

## How to run

Requires **Python 3.9-3.12**. The pinned `numpy==2.0.2` publishes wheels up to
cp312; on 3.13 pip falls back to compiling it from source and the build fails.
CI runs 3.12.

```
pip install -r requirements.txt
python model/build_model.py        # regenerates data/final, outputs/tables, outputs/charts
jupyter notebook                   # then run notebooks/01 through 06 in order
```

`build_model.py` is the source of truth for every number in this README — it reads
`data/processed/paypal_historicals.csv`, `data/external/comps/trading_comps_2026-07-16.csv`,
and `data/external/precedent_deals/precedent_transactions.csv`, and writes everything under
`data/final/`, `outputs/tables/`, and `outputs/charts/`. The notebooks consume those outputs;
re-run the script first if you change an assumption.

## Limitations

- **Deal terms are unconfirmed.** Every bid-specific fact — price, financing structure,
  ownership split — traces to Reuters "sources familiar with the matter" reporting from
  2026-07-14, republished elsewhere on 2026-07-15. No 8-K, press release, or statement from
  PayPal, Stripe, or Advent exists as of this writing. If the reported terms are wrong, the
  entire comparison to $60.50 is moot.
- **No accretion/dilution analysis.** Stripe is private and doesn't disclose financials, so
  there's no acquirer P&L to model pro forma EPS impact against. This is a standalone
  fairness view only, not a full M&A model.
- **Precedent premiums vary by target growth profile.** The 8.5x-10.1x bracket spans a
  "mature/compressed" re-trade (Worldpay/Global Payments 2025) and a "healthy-growth" deal
  (Worldpay/GTCR 2023) for the same underlying asset 18 months apart. Where PayPal's current
  growth trajectory falls on that spectrum is a judgment call, not a fact.
- **Regulatory risk is not modeled.** Analyst commentary flags potential antitrust scrutiny
  (combined entity could approach ~65% of global online payment volume by some estimates) and
  a possible Braintree/Venmo divestiture requirement. None of that is reflected in the
  valuation methods above, which price the business, not the deal's probability of closing.
- **This is a live situation.** PayPal's board is reported to meet around 2026-07-20. Price,
  terms, or the deal's existence could change before this analysis is read. Treat the
  2026-07-16 snapshot date on every market input as a hard boundary on relevance.

## Licence

The code — `model/build_model.py`, `presentation/build_deck.py`, `reports/build_memo.py` —
is MIT, see [`LICENSE`](LICENSE), free to reuse with attribution. The written analysis in
`reports/` and `presentation/` is the author's own work and is not covered by that grant;
see [`NOTICE.md`](NOTICE.md).

## Disclaimer

Independent analytical exercise, not investment advice and not a recommendation to buy or
sell any security. PayPal (NASDAQ: PYPL) is a live traded security and the transaction
analysed here was unconfirmed reporting at the time of writing. Figures are point-in-time
as at the 2026-07-16 close. The author holds no position.

## Author

Shaswat Sharma

[shaswatsharma.work@gmail.com](mailto:shaswatsharma.work@gmail.com) · [LinkedIn](https://www.linkedin.com/in/shaswatsharma49)
