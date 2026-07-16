# PayPal FY2025 Results — Earnings-Release Exhibit Summary

Compiled from the FY2025 earnings-release exhibit (8-K) and the FY2025 10-K (filed
2026-02-03), via SEC EDGAR. Figures match `data/processed/paypal_historicals.csv`, which is
the machine-readable version the model consumes — this file is the narrative exhibit.

## Headline figures (FY2025, ended 2025-12-31)

| Metric | FY2025 | FY2024 | Change |
|---|---|---|---|
| Net revenue | $33,172M | $31,797M | +4% |
| GAAP operating income | $6,065M (18.3% margin) | $5,325M (16.7%) | +14% |
| Non-GAAP operating income | $6,378M (19.2% margin) | $5,838M (18.4%) | +9% |
| GAAP net income | $5,233M | $4,147M | +26% |
| GAAP diluted EPS | $5.41 | $3.99 | +36% |
| Non-GAAP diluted EPS | $5.31 | $4.65 | +14% |
| Diluted shares | 968M | 1,039M | -7% |
| Operating cash flow | $6,416M | $7,450M | -14% |
| Free cash flow | $5,564M | $6,767M | -18% |
| Adjusted free cash flow | $6,411M | $6,634M | -3% |

## Items to read carefully

- **GAAP EPS is flattered by non-operating gains.** FY2025 GAAP EPS includes roughly
  $0.14 of gains on strategic investments and crypto holdings; non-GAAP ($5.31) is the
  cleaner operating read.
- **Share count is doing heavy lifting.** ~$6.05B of buybacks in FY2025 (after ~$6.0B in
  FY2024, under the $15B authorization added February 2025); diluted shares fell 7% in the
  year. A meaningful share of EPS growth is denominator, not numerator.
- **First-ever dividend.** A quarterly cash dividend of $0.14/share was initiated with
  the FY2025 results; first payment March 2026.
- **Transaction margin dollars** (management's preferred unit-economics measure):
  $15,465M for FY2025; $14,235M excluding interest on customer balances ($1,230M).

## FY2026 guidance (as given with FY2025 results)

- GAAP diluted EPS: mid-single-digit **decline**
- Non-GAAP diluted EPS: low-single-digit decline to slightly positive
- Adjusted free cash flow: >= $6B

Guidance landed below the prior ~+8% analyst consensus — the more useful signal of
underlying momentum than the trailing EPS trend, and the reason the bear DCF case anchors
its growth path to the low end of guidance.

## Non-GAAP definition note

All non-GAAP figures above (and everywhere in this repo) use PayPal's **recast**
definition introduced with the FY2024 release: stock-based compensation is expensed, not
added back. FY2023 comparisons on the originally-reported basis are not valid — see the
methodology flag in `data/raw/sec_filings/paypal_financials_fy23_25_q126.md`.
