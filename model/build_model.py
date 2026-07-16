"""
PayPal standalone valuation model: DCF, trading comps, precedent transactions,
sources & uses, football field synthesis. Reads raw/processed/external data,
writes computed outputs to data/final, outputs/tables, outputs/charts.
"""
import json
import csv
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_PROCESSED = ROOT / "data" / "processed"
DATA_EXTERNAL = ROOT / "data" / "external"
DATA_FINAL = ROOT / "data" / "final"
OUT_CHARTS = ROOT / "outputs" / "charts"
OUT_TABLES = ROOT / "outputs" / "tables"
for d in [DATA_FINAL, OUT_CHARTS, OUT_TABLES]:
    d.mkdir(parents=True, exist_ok=True)

PALETTE = {
    "navy": "#0B2545", "blue": "#1B6CA8", "teal": "#2E9E9E",
    "amber": "#D98E04", "grey": "#8C93A6", "red": "#B4413C", "green": "#1E8E5A",
}
plt.rcParams.update({
    "font.family": "Helvetica Neue", "font.size": 10.5,
    "axes.edgecolor": "#444444", "axes.linewidth": 0.8,
    "figure.dpi": 100,
})

# ---------------------------------------------------------------------------
# 1. LOAD DATA
# ---------------------------------------------------------------------------
hist = pd.read_csv(DATA_PROCESSED / "paypal_historicals.csv")
comps = pd.read_csv(DATA_EXTERNAL / "comps" / "trading_comps_2026-07-16.csv")
precedents = pd.read_csv(DATA_EXTERNAL / "precedent_deals" / "precedent_transactions.csv")

fy25 = hist[hist.period == "FY2025"].iloc[0]
q1_26 = hist[hist.period == "Q1_2026"].iloc[0]

# ---------------------------------------------------------------------------
# 2. DCF — 3-CASE FCF PROJECTION
# ---------------------------------------------------------------------------
BASE_REVENUE = fy25.revenue_m  # $33,172M, FY2025 actual, DCF projection base year
BASE_MARGIN = fy25.nongaap_op_income_m / fy25.revenue_m  # 19.23%, non-GAAP op margin, FY2025 actual
TAX_RATE = 0.20
CAPEX_PCT_REV = fy25.capex_m / fy25.revenue_m  # 2.57%, FY2025 actual
DA_PCT_REV = 0.030  # assumption: D&A ~3.0% of revenue, consistent with capex reinvestment level
NWC_PCT_CHANGE_REV = 0.0  # assumption: working-capital-light payments platform, no material NWC drag
CURRENT_DEBT = 11600.0  # $M, Q1 2026, PayPal-reported
CURRENT_CASH_INV = 13500.0  # $M, Q1 2026, PayPal-reported (cash + ST + LT investments)
NET_CASH = CURRENT_CASH_INV - CURRENT_DEBT  # net cash position
DILUTED_SHARES = 890.0  # $M, current estimate: Q1'26 wtd-avg diluted (920M) trending toward
                          # 2026-07-16 actual shares out (882.11M) as buybacks continue; stated assumption

SCENARIOS = {
    # Bear: growth stays near the FY2026 guided EPS-decline trajectory, margin gives back
    # ground to fee/interchange pressure. Base: modest normalization, small margin gain from
    # transaction-margin initiatives management has flagged. Bull: reacceleration via Venmo
    # monetization / Braintree scale / stablecoin economics, still well short of FY2021-era growth.
    "bear": {"growth": [0.015, 0.015, 0.020, 0.020, 0.020], "margin_end": 0.175, "terminal_growth": 0.020},
    "base": {"growth": [0.035, 0.040, 0.045, 0.045, 0.045], "margin_end": 0.195, "terminal_growth": 0.025},
    "bull": {"growth": [0.055, 0.060, 0.060, 0.060, 0.060], "margin_end": 0.205, "terminal_growth": 0.030},
}

RISK_FREE = 0.0458          # 10yr UST, 2026-07-14
BETA = 1.33                  # stockanalysis.com, 2026-07-16
ERP = 0.045                  # midpoint of Damodaran July 2026 update range (4.17%-4.45%), rounded
COMPANY_SPECIFIC_PREMIUM = 0.005  # assumption: 50bp add-on for standalone execution/regulatory-overhang
                                    # risk specific to PayPal in the current environment, not market-wide beta risk
COST_OF_EQUITY = RISK_FREE + BETA * ERP + COMPANY_SPECIFIC_PREMIUM
PRETAX_COST_OF_DEBT = 0.045   # assumption: PayPal is investment-grade, modest spread over risk-free
AFTER_TAX_COST_OF_DEBT = PRETAX_COST_OF_DEBT * (1 - TAX_RATE)
MARKET_CAP = 50600.0  # $M, 2026-07-16
E_WEIGHT = MARKET_CAP / (MARKET_CAP + CURRENT_DEBT)
D_WEIGHT = CURRENT_DEBT / (MARKET_CAP + CURRENT_DEBT)
WACC_BASE = E_WEIGHT * COST_OF_EQUITY + D_WEIGHT * AFTER_TAX_COST_OF_DEBT
TERMINAL_GROWTH_BASE = 0.025

def project_fcf(growth_rates, margin_end):
    revs, margins, fcfs = [], [], []
    rev = BASE_REVENUE
    margin_start = BASE_MARGIN
    n = len(growth_rates)
    for i, g in enumerate(growth_rates):
        rev = rev * (1 + g)
        margin = margin_start + (margin_end - margin_start) * (i + 1) / n
        ebit = rev * margin
        nopat = ebit * (1 - TAX_RATE)
        da = rev * DA_PCT_REV
        capex = rev * CAPEX_PCT_REV
        dnwc = rev * NWC_PCT_CHANGE_REV
        fcf = nopat + da - capex - dnwc
        revs.append(rev); margins.append(margin); fcfs.append(fcf)
    return revs, margins, fcfs

def dcf_value(fcfs, wacc, terminal_growth, shares=DILUTED_SHARES, net_cash=NET_CASH):
    pv_fcf = sum(fcf / (1 + wacc) ** (i + 1) for i, fcf in enumerate(fcfs))
    tv = fcfs[-1] * (1 + terminal_growth) / (wacc - terminal_growth)
    pv_tv = tv / (1 + wacc) ** len(fcfs)
    ev = pv_fcf + pv_tv
    equity_value = ev + net_cash
    value_per_share = equity_value / shares
    tv_share_of_value = pv_tv / ev
    return {
        "pv_fcf_m": pv_fcf, "pv_tv_m": pv_tv, "ev_m": ev,
        "equity_value_m": equity_value, "value_per_share": value_per_share,
        "tv_pct_of_ev": tv_share_of_value,
    }

dcf_results = {}
dcf_projections = {}
for name, params in SCENARIOS.items():
    revs, margins, fcfs = project_fcf(params["growth"], params["margin_end"])
    result = dcf_value(fcfs, WACC_BASE, params["terminal_growth"])
    dcf_results[name] = result
    dcf_projections[name] = {"revenue_m": revs, "margin": margins, "fcf_m": fcfs}

# Exit-multiple cross-check on the base case (apply a 9.0x terminal EV/EBITDA to final-year EBITDA)
base_final_rev = dcf_projections["base"]["revenue_m"][-1]
base_final_margin = dcf_projections["base"]["margin"][-1]
base_final_ebitda = base_final_rev * base_final_margin + base_final_rev * DA_PCT_REV
EXIT_MULTIPLE = 9.0
exit_tv = base_final_ebitda * EXIT_MULTIPLE
pv_exit_tv = exit_tv / (1 + WACC_BASE) ** 5
pv_fcf_base = sum(fcf / (1 + WACC_BASE) ** (i + 1) for i, fcf in enumerate(dcf_projections["base"]["fcf_m"]))
ev_exit_method = pv_fcf_base + pv_exit_tv
value_per_share_exit_method = (ev_exit_method + NET_CASH) / DILUTED_SHARES

# Sensitivity grid (base case) — WACC x terminal growth
wacc_range = [0.080, 0.085, 0.090, 0.095, 0.100, 0.105]
tg_range = [0.015, 0.020, 0.025, 0.030, 0.035]
sens_grid = []
for w in wacc_range:
    row = []
    for tg in tg_range:
        if w <= tg:
            row.append(None)
            continue
        r = dcf_value(dcf_projections["base"]["fcf_m"], w, tg)
        row.append(round(r["value_per_share"], 2))
    sens_grid.append(row)
sens_df = pd.DataFrame(sens_grid, index=[f"{w:.1%}" for w in wacc_range], columns=[f"{t:.1%}" for t in tg_range])
sens_df.to_csv(OUT_TABLES / "dcf_sensitivity_wacc_terminal_growth.csv")

# ---------------------------------------------------------------------------
# 3. TRADING COMPS VALUATION
# ---------------------------------------------------------------------------
pypl_row = comps[comps.ticker == "PYPL"].iloc[0]
peer_all = comps[comps.ticker != "PYPL"].copy()
peer_ex_block = peer_all[peer_all.ticker != "XYZ"].copy()

# Margin check: PayPal's EBITDA margin sits far below every peer's (payments-processor peers
# run materially higher-margin models). EV/Revenue multiples from these peers therefore do not
# transfer cleanly onto PayPal's revenue base and are shown only as a secondary reference below,
# not blended into the primary comps range or the football field.
comps["ebitda_margin"] = comps["ttm_ebitda_usd_b"] / comps["ttm_revenue_usd_b"]
margin_check = comps[["ticker", "ebitda_margin"]].set_index("ticker")["ebitda_margin"].to_dict()

def implied_value_from_multiple(multiple, basis, metric_value_b, net_cash_m=NET_CASH, shares=DILUTED_SHARES):
    if basis == "ev_ebitda":
        ev_m = multiple * metric_value_b * 1000
    else:  # ev_revenue
        ev_m = multiple * metric_value_b * 1000
    equity_value_m = ev_m + net_cash_m
    return equity_value_m / shares

comps_summary = {
    "peer_median_ev_ebitda_ex_block": peer_ex_block.ev_ebitda.median(),
    "peer_median_ev_ebitda_all": peer_all.ev_ebitda.median(),
    "peer_median_ev_revenue_ex_block": peer_ex_block.ev_revenue.median(),
    "peer_median_ev_revenue_all": peer_all.ev_revenue.median(),
}
comps_valuation = {
    "ev_ebitda_ex_block": implied_value_from_multiple(
        comps_summary["peer_median_ev_ebitda_ex_block"], "ev_ebitda", pypl_row.ttm_ebitda_usd_b),
    "ev_ebitda_all": implied_value_from_multiple(
        comps_summary["peer_median_ev_ebitda_all"], "ev_ebitda", pypl_row.ttm_ebitda_usd_b),
    "ev_revenue_ex_block": implied_value_from_multiple(
        comps_summary["peer_median_ev_revenue_ex_block"], "ev_revenue", pypl_row.ttm_revenue_usd_b),
    "ev_revenue_all": implied_value_from_multiple(
        comps_summary["peer_median_ev_revenue_all"], "ev_revenue", pypl_row.ttm_revenue_usd_b),
}

# ---------------------------------------------------------------------------
# 4. PRECEDENT TRANSACTIONS VALUATION
# ---------------------------------------------------------------------------
PRECEDENT_LOW = 8.5   # Worldpay/Global Payments 2025-26, mature/compressed anchor
PRECEDENT_HIGH = 10.1  # EVO/Global Payments 2022 & Worldpay/GTCR 2023, healthy-growth anchor
PRECEDENT_NUVEI_REFERENCE = 14.0  # shown separately, distressed-base outlier, not in primary bracket

precedent_valuation = {
    "low": implied_value_from_multiple(PRECEDENT_LOW, "ev_ebitda", pypl_row.ttm_ebitda_usd_b),
    "high": implied_value_from_multiple(PRECEDENT_HIGH, "ev_ebitda", pypl_row.ttm_ebitda_usd_b),
    "nuvei_reference": implied_value_from_multiple(PRECEDENT_NUVEI_REFERENCE, "ev_ebitda", pypl_row.ttm_ebitda_usd_b),
}

# ---------------------------------------------------------------------------
# 5. SOURCES & USES
# ---------------------------------------------------------------------------
OFFER_PRICE = 60.50
FULLY_DILUTED_SHARES_FOR_OFFER = 890.0  # $M, consistent with DCF share count assumption
equity_purchase_price = OFFER_PRICE * FULLY_DILUTED_SHARES_FOR_OFFER
debt_refi = CURRENT_DEBT
TRANSACTION_FEE_PCT = 0.010  # assumption: ~1.0% of deal value for financing/advisory/legal fees, not reported
transaction_fees = equity_purchase_price * TRANSACTION_FEE_PCT
total_uses = equity_purchase_price + debt_refi + transaction_fees

reported_debt_financing = 50000.0
reported_equity_financing = 17000.0
total_sources = reported_debt_financing + reported_equity_financing
sources_uses_cushion = total_sources - total_uses

sources_uses = {
    "sources": {
        "New debt financing (reported)": reported_debt_financing,
        "Sponsor/strategic equity (Stripe + Advent + Block, reported combined)": reported_equity_financing,
        "Total sources": total_sources,
    },
    "uses": {
        "Equity purchase price ($60.50 x ~890M fully diluted shares)": equity_purchase_price,
        "Refinancing of existing PayPal debt": debt_refi,
        "Estimated transaction fees (assumption: 1.0% of deal value)": transaction_fees,
        "Total uses": total_uses,
    },
    "cushion_m": sources_uses_cushion,
}

# ---------------------------------------------------------------------------
# 6. FOOTBALL FIELD SUMMARY
# ---------------------------------------------------------------------------
football_field = {
    "DCF (bear-bull scenarios)": (dcf_results["bear"]["value_per_share"], dcf_results["bull"]["value_per_share"]),
    "Trading comps (EV/EBITDA, ex-Block vs all-peer)": (
        min(comps_valuation["ev_ebitda_ex_block"], comps_valuation["ev_ebitda_all"]),
        max(comps_valuation["ev_ebitda_ex_block"], comps_valuation["ev_ebitda_all"]),
    ),
    "Precedent transactions (8.5x-10.1x bracket)": (precedent_valuation["low"], precedent_valuation["high"]),
}

# ---------------------------------------------------------------------------
# 7. SAVE ALL OUTPUTS
# ---------------------------------------------------------------------------
output = {
    "assumptions": {
        "base_revenue_m": BASE_REVENUE, "base_margin": BASE_MARGIN, "tax_rate": TAX_RATE,
        "capex_pct_rev": CAPEX_PCT_REV, "da_pct_rev": DA_PCT_REV,
        "risk_free_rate": RISK_FREE, "beta": BETA, "erp": ERP,
        "cost_of_equity": COST_OF_EQUITY, "pretax_cost_of_debt": PRETAX_COST_OF_DEBT,
        "after_tax_cost_of_debt": AFTER_TAX_COST_OF_DEBT,
        "e_weight": E_WEIGHT, "d_weight": D_WEIGHT, "wacc": WACC_BASE,
        "terminal_growth": TERMINAL_GROWTH_BASE, "exit_multiple": EXIT_MULTIPLE,
        "diluted_shares_m": DILUTED_SHARES, "net_cash_m": NET_CASH,
        "current_debt_m": CURRENT_DEBT, "current_cash_inv_m": CURRENT_CASH_INV,
    },
    "dcf_results": dcf_results,
    "dcf_exit_method_value_per_share": value_per_share_exit_method,
    "dcf_projections": dcf_projections,
    "comps_summary": comps_summary,
    "comps_valuation": comps_valuation,
    "comps_ebitda_margin_check": margin_check,
    "precedent_valuation": precedent_valuation,
    "sources_uses": sources_uses,
    "football_field": football_field,
    "offer_price": OFFER_PRICE,
    "current_price": 57.36,
    "unaffected_price": 47.37,
}

with open(DATA_FINAL / "valuation_outputs.json", "w") as f:
    json.dump(output, f, indent=2, default=str)

# Flat CSV summaries for the Excel model / notebooks to consume
pd.DataFrame([
    {"scenario": k, "value_per_share": round(v["value_per_share"], 2),
     "ev_m": round(v["ev_m"]), "tv_pct_of_ev": round(v["tv_pct_of_ev"], 3)}
    for k, v in dcf_results.items()
]).to_csv(DATA_FINAL / "dcf_summary.csv", index=False)

pd.DataFrame([
    {"method": "Comps EV/EBITDA (ex-Block)", "value_per_share": round(comps_valuation["ev_ebitda_ex_block"], 2)},
    {"method": "Comps EV/EBITDA (all peers)", "value_per_share": round(comps_valuation["ev_ebitda_all"], 2)},
    {"method": "Comps EV/Revenue (ex-Block)", "value_per_share": round(comps_valuation["ev_revenue_ex_block"], 2)},
    {"method": "Comps EV/Revenue (all peers)", "value_per_share": round(comps_valuation["ev_revenue_all"], 2)},
    {"method": "Precedent low (8.5x, mature/compressed)", "value_per_share": round(precedent_valuation["low"], 2)},
    {"method": "Precedent high (10.1x, healthy growth)", "value_per_share": round(precedent_valuation["high"], 2)},
    {"method": "Precedent Nuvei reference (14.0x, distressed-base, not in primary bracket)",
     "value_per_share": round(precedent_valuation["nuvei_reference"], 2)},
]).to_csv(DATA_FINAL / "relative_valuation_summary.csv", index=False)

# WACC crossover check: what discount rate would make the base-case DCF ≈ the offer price?
def base_case_value_at(wacc, tg):
    fcfs = dcf_projections["base"]["fcf_m"]
    pv_fcf = sum(f / (1 + wacc) ** (i + 1) for i, f in enumerate(fcfs))
    tv = fcfs[-1] * (1 + tg) / (wacc - tg)
    pv_tv = tv / (1 + wacc) ** len(fcfs)
    return (pv_fcf + pv_tv + NET_CASH) / DILUTED_SHARES

crossover_wacc = None
for w in np.arange(0.095, 0.16, 0.0005):
    if base_case_value_at(w, 0.020) <= OFFER_PRICE:
        crossover_wacc = w
        break
output["wacc_crossover_to_offer_price"] = crossover_wacc

# ---------------------------------------------------------------------------
# 6b. REVERSE DCF — what does the $47.37 unaffected price have to believe?
# ---------------------------------------------------------------------------
# The base case says $93.65; the market closed at $47.37 the day before the story
# broke. Rather than assert the market was wrong, solve for what $47.37 implies,
# moving ONE lever at a time off the base case and holding everything else fixed.

UNAFFECTED_PRICE = 47.37

def _bisect(f, lo, hi, tol=1e-7, iters=200):
    """Root of f on [lo, hi] by bisection; f(lo) and f(hi) must differ in sign."""
    flo, fhi = f(lo), f(hi)
    if flo * fhi > 0:
        return None
    for _ in range(iters):
        mid = (lo + hi) / 2
        fm = f(mid)
        if abs(fm) < tol:
            return mid
        if flo * fm < 0:
            hi, fhi = mid, fm
        else:
            lo, flo = mid, fm
    return (lo + hi) / 2

# Lever 1 — implied discount rate: base-case cash flows, solve WACC
implied_wacc = _bisect(
    lambda w: base_case_value_at(w, TERMINAL_GROWTH_BASE) - UNAFFECTED_PRICE,
    0.10, 0.30)

# Lever 2 — implied revenue path: base margin path and WACC, solve the constant
# 5-year revenue growth rate
def value_at_const_growth(g):
    _, _, fcfs = project_fcf([g] * 5, SCENARIOS["base"]["margin_end"])
    return dcf_value(fcfs, WACC_BASE, TERMINAL_GROWTH_BASE)["value_per_share"]

implied_const_growth = _bisect(
    lambda g: value_at_const_growth(g) - UNAFFECTED_PRICE, -0.60, 0.10)

# Lever 3 — implied profitability: base growth path and WACC, solve the terminal
# non-GAAP operating margin the price implies
def value_at_terminal_margin(m):
    _, _, fcfs = project_fcf(SCENARIOS["base"]["growth"], m)
    return dcf_value(fcfs, WACC_BASE, TERMINAL_GROWTH_BASE)["value_per_share"]

implied_terminal_margin = _bisect(
    lambda m: value_at_terminal_margin(m) - UNAFFECTED_PRICE, 0.005, 0.25)

reverse_dcf = {
    "unaffected_price": UNAFFECTED_PRICE,
    "implied_wacc": implied_wacc,
    "implied_const_revenue_growth": implied_const_growth,
    "implied_terminal_margin": implied_terminal_margin,
}
output["reverse_dcf_unaffected_price"] = reverse_dcf

pd.DataFrame([
    {"lever": "Discount rate (WACC)", "base_case": f"{WACC_BASE:.2%}",
     "implied_by_$47.37": f"{implied_wacc:.2%}" if implied_wacc else "n/a",
     "held_fixed": "base-case growth/margin path, 2.5% terminal growth"},
    {"lever": "Revenue growth (constant, 5yr)", "base_case": "3.5-4.5%/yr",
     "implied_by_$47.37": f"{implied_const_growth:.1%}/yr" if implied_const_growth else "n/a",
     "held_fixed": "base margin path, 9.67% WACC, 2.5% terminal growth"},
    {"lever": "Terminal non-GAAP op. margin", "base_case": "19.5%",
     "implied_by_$47.37": f"{implied_terminal_margin:.1%}" if implied_terminal_margin else "n/a",
     "held_fixed": "base growth path, 9.67% WACC, 2.5% terminal growth"},
]).to_csv(OUT_TABLES / "reverse_dcf_unaffected_price.csv", index=False)

with open(DATA_FINAL / "valuation_outputs.json", "w") as f:
    json.dump(output, f, indent=2, default=str)

# ---------------------------------------------------------------------------
# 8. CHARTS (300 DPI, saved to outputs/charts)
# ---------------------------------------------------------------------------

def style_ax(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", linewidth=0.5, color="#DADFE6", zorder=0)
    ax.set_axisbelow(True)

# Chart 1 — Revenue & non-GAAP operating margin trend
fig, ax1 = plt.subplots(figsize=(8, 4.5), dpi=300)
periods = ["FY2023", "FY2024", "FY2025"]
revs = hist[hist.period.isin(periods)]["revenue_m"] / 1000
margins = hist[hist.period.isin(periods)]["nongaap_op_income_m"] / hist[hist.period.isin(periods)]["revenue_m"] * 100
ax1.bar(periods, revs, color=PALETTE["blue"], width=0.5, zorder=3, label="Net revenue ($B)")
ax1.set_ylabel("Net revenue ($B)", color=PALETTE["navy"])
style_ax(ax1)
ax2 = ax1.twinx()
ax2.plot(periods, margins, color=PALETTE["amber"], marker="o", linewidth=2.2, zorder=4, label="Non-GAAP operating margin")
ax2.set_ylabel("Non-GAAP operating margin (%)", color=PALETTE["amber"])
ax2.spines["top"].set_visible(False)
# headroom so the top label stays inside the axes, and a white backing so
# labels stay legible where the line crosses the revenue bars
ax2.set_ylim(margins.min() - 0.9, margins.max() + 0.9)
for i, (r, m) in enumerate(zip(revs, margins)):
    ax1.text(i, r + 0.8, f"${r:.1f}B", ha="center", fontsize=9, color=PALETTE["navy"])
    ax2.text(i, m + 0.28, f"{m:.1f}%", ha="center", fontsize=9, color="#95610A",
             bbox=dict(boxstyle="round,pad=0.25", facecolor="white", edgecolor="none", alpha=0.85))
ax1.set_title("PayPal: revenue growth is decelerating while margin expands", fontsize=11.5, color=PALETTE["navy"], loc="left")
fig.text(0.99, 0.01, "Source: PayPal 10-K filings, FY2023-FY2025", ha="right", fontsize=7.5, color=PALETTE["grey"])
fig.tight_layout()
fig.savefig(OUT_CHARTS / "revenue_margin_trend.png", dpi=300)
plt.close(fig)

# Chart 2 — GAAP vs non-GAAP diluted EPS
fig, ax = plt.subplots(figsize=(8, 4.5), dpi=300)
x = np.arange(len(periods))
gaap_eps = hist[hist.period.isin(periods)]["gaap_diluted_eps"].values
nongaap_eps = hist[hist.period.isin(periods)]["nongaap_diluted_eps"].values
w = 0.34
ax.bar(x - w / 2, gaap_eps, width=w, color=PALETTE["navy"], label="GAAP diluted EPS", zorder=3)
ax.bar(x + w / 2, nongaap_eps, width=w, color=PALETTE["teal"], label="Non-GAAP diluted EPS", zorder=3)
for xi, v in zip(x - w / 2, gaap_eps):
    ax.text(xi, v + 0.08, f"${v:.2f}", ha="center", fontsize=8.5, color=PALETTE["navy"])
for xi, v in zip(x + w / 2, nongaap_eps):
    ax.text(xi, v + 0.08, f"${v:.2f}", ha="center", fontsize=8.5, color="#1D6E6E")
ax.set_xticks(x); ax.set_xticklabels(periods)
ax.set_ylabel("Diluted EPS ($)")
style_ax(ax)
ax.legend(frameon=False, loc="upper left")
ax.set_title("EPS growth outpaces net-income growth as buybacks cut share count ~17%", fontsize=11, color=PALETTE["navy"], loc="left")
fig.text(0.99, 0.01, "Source: PayPal 10-K / earnings releases, FY2023 shown on recast non-GAAP basis", ha="right", fontsize=7.5, color=PALETTE["grey"])
fig.tight_layout()
fig.savefig(OUT_CHARTS / "eps_gaap_vs_nongaap.png", dpi=300)
plt.close(fig)

# Chart 3 — Trading comps: EV/EBITDA vs EBITDA margin (bubble = revenue scale)
fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
colors = [PALETTE["grey"], PALETTE["blue"], PALETTE["teal"], PALETTE["green"], PALETTE["red"]]
for i, row in comps.iterrows():
    c = PALETTE["red"] if row.ticker == "PYPL" else colors[i % len(colors)]
    ax.scatter(row.ebitda_margin * 100, row.ev_ebitda, s=row.ttm_revenue_usd_b * 22, color=c, alpha=0.75,
               edgecolor="white", linewidth=1, zorder=3)
    ax.annotate(row.ticker, (row.ebitda_margin * 100, row.ev_ebitda), textcoords="offset points",
                xytext=(0, 12), ha="center", fontsize=9.5, color=PALETTE["navy"], fontweight="bold" if row.ticker == "PYPL" else "normal")
ax.set_xlabel("TTM EBITDA margin (%)")
ax.set_ylabel("EV / EBITDA (x)")
style_ax(ax)
ax.set_title("PayPal trades at a low multiple and the lowest margin in its comp set", fontsize=11, color=PALETTE["navy"], loc="left")
fig.text(0.99, 0.01, "Source: stockanalysis.com, snapshot 2026-07-16. Bubble size ~ TTM revenue.", ha="right", fontsize=7.5, color=PALETTE["grey"])
fig.tight_layout()
fig.savefig(OUT_CHARTS / "comps_margin_multiple.png", dpi=300)
plt.close(fig)

# Chart 4 — DCF sensitivity heatmap (WACC x terminal growth)
fig, ax = plt.subplots(figsize=(8, 5), dpi=300)
sens_arr = sens_df.values.astype(float)
im = ax.imshow(sens_arr, cmap="RdYlGn", aspect="auto")
ax.set_xticks(range(len(tg_range))); ax.set_xticklabels([f"{t:.1%}" for t in tg_range])
ax.set_yticks(range(len(wacc_range))); ax.set_yticklabels([f"{w:.1%}" for w in wacc_range])
ax.set_xlabel("Terminal growth rate"); ax.set_ylabel("WACC")
_hm_norm = plt.Normalize(vmin=np.nanmin(sens_arr), vmax=np.nanmax(sens_arr))
_hm_cmap = plt.get_cmap("RdYlGn")
for i in range(len(wacc_range)):
    for j in range(len(tg_range)):
        v = sens_arr[i, j]
        if not np.isnan(v):
            # pick label color off the actual cell luminance so no cell is unreadable
            rgba = _hm_cmap(_hm_norm(v))
            lum = 0.299 * rgba[0] + 0.587 * rgba[1] + 0.114 * rgba[2]
            ax.text(j, i, f"${v:.0f}", ha="center", va="center", fontsize=9,
                    color="white" if lum < 0.55 else "#111111")
ax.set_title("Base-case DCF value per share: WACC x terminal growth", fontsize=11, color=PALETTE["navy"], loc="left")
fig.text(0.99, 0.01, f"Offer price: $60.50 | Base case WACC: {WACC_BASE:.2%}", ha="right", fontsize=7.5, color=PALETTE["grey"])
fig.tight_layout()
fig.savefig(OUT_CHARTS / "dcf_sensitivity_heatmap.png", dpi=300)
plt.close(fig)

# Chart 5 — Football field
fig, ax = plt.subplots(figsize=(9, 4.8), dpi=300)
labels = list(football_field.keys())
lows = [football_field[k][0] for k in labels]
highs = [football_field[k][1] for k in labels]
y = np.arange(len(labels))
bar_colors = [PALETTE["blue"], PALETTE["teal"], PALETTE["grey"]]
for i, (lo, hi) in enumerate(zip(lows, highs)):
    ax.barh(y[i], hi - lo, left=lo, height=0.5, color=bar_colors[i % len(bar_colors)], zorder=3)
    ax.text(lo - 1.5, y[i], f"${lo:.0f}", ha="right", va="center", fontsize=9.5, color=PALETTE["navy"])
    ax.text(hi + 1.5, y[i], f"${hi:.0f}", ha="left", va="center", fontsize=9.5, color=PALETTE["navy"])
ax.set_yticks(y); ax.set_yticklabels(labels, fontsize=10)
ax.axvline(OFFER_PRICE, color=PALETTE["red"], linewidth=2, zorder=4)
ax.text(OFFER_PRICE, len(labels) - 0.15, f"  Offer: ${OFFER_PRICE:.2f}", color=PALETTE["red"], fontsize=10, fontweight="bold", va="bottom")
ax.axvline(57.36, color=PALETTE["grey"], linewidth=1.4, linestyle="--", zorder=4)
ax.text(57.36, -0.62, f"Current: $57.36", color=PALETTE["grey"], fontsize=8.5, ha="center", va="top")
style_ax(ax)
ax.set_xlabel("Value per share ($)")
ax.set_title("All three methods bracket above the $60.50 offer", fontsize=12, color=PALETTE["navy"], loc="left")
fig.text(0.99, 0.01, "DCF: bear-bull scenario range. Comps: EV/EBITDA ex-Block to all-peer. Precedent: 8.5x-10.1x EV/EBITDA bracket.", ha="right", fontsize=7.2, color=PALETTE["grey"])
fig.tight_layout()
fig.savefig(OUT_CHARTS / "football_field.png", dpi=300)
plt.close(fig)

print("Charts saved to", OUT_CHARTS)
print("WACC crossover to offer price (base case, TG=2.0%):", f"{crossover_wacc:.2%}" if crossover_wacc else "not reached in range")
print("WACC:", round(WACC_BASE * 100, 2), "%")
print("Cost of equity:", round(COST_OF_EQUITY * 100, 2), "%")
print("DCF bear/base/bull value per share:",
      round(dcf_results["bear"]["value_per_share"], 2),
      round(dcf_results["base"]["value_per_share"], 2),
      round(dcf_results["bull"]["value_per_share"], 2))
print("DCF base TV % of EV:", round(dcf_results["base"]["tv_pct_of_ev"] * 100, 1), "%")
print("Exit-multiple cross-check (base case):", round(value_per_share_exit_method, 2))
print("Comps EV/EBITDA ex-Block implied:", round(comps_valuation["ev_ebitda_ex_block"], 2))
print("Comps EV/Revenue ex-Block implied:", round(comps_valuation["ev_revenue_ex_block"], 2))
print("Precedent low/high:", round(precedent_valuation["low"], 2), round(precedent_valuation["high"], 2))
print("Sources & uses cushion ($M):", round(sources_uses_cushion, 1))
print("Saved outputs to", DATA_FINAL)
