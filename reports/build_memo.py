"""Builds the investment recommendation memo as a PDF.

Every figure is read from data/final/valuation_outputs.json — re-run
model/build_model.py first if an assumption changes, then this script.
"""
import json
from pathlib import Path
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, Image, HRFlowable, KeepTogether)

ROOT = Path(__file__).resolve().parent.parent
with open(ROOT / "data" / "final" / "valuation_outputs.json") as f:
    V = json.load(f)
CHARTS = ROOT / "outputs" / "charts"

NAVY = HexColor("#0B2545")
BLUE = HexColor("#1B6CA8")
GREY = HexColor("#5A5A5A")
INK = HexColor("#222222")
LIGHT = HexColor("#F4F6F9")
BORDER = HexColor("#D0D5DD")
WHITE = HexColor("#FFFFFF")

S_TITLE = ParagraphStyle("title", fontName="Helvetica-Bold", fontSize=19,
                         leading=24, textColor=NAVY, spaceAfter=6)
S_SUB = ParagraphStyle("sub", fontName="Helvetica-Oblique", fontSize=11.5,
                       leading=15, textColor=BLUE, spaceAfter=2)
S_META = ParagraphStyle("meta", fontName="Helvetica", fontSize=9.5,
                        leading=13, textColor=GREY, spaceAfter=10)
S_H1 = ParagraphStyle("h1", fontName="Helvetica-Bold", fontSize=13.5,
                      leading=17, textColor=NAVY, spaceBefore=14, spaceAfter=6)
S_H2 = ParagraphStyle("h2", fontName="Helvetica-Bold", fontSize=11.5,
                      leading=15, textColor=NAVY, spaceBefore=10, spaceAfter=5)
S_BODY = ParagraphStyle("body", fontName="Helvetica", fontSize=9.8,
                        leading=14.2, textColor=INK, spaceAfter=7,
                        alignment=TA_LEFT)
S_CAPTION = ParagraphStyle("caption", fontName="Helvetica-Oblique", fontSize=8,
                           leading=11, textColor=GREY, spaceBefore=3,
                           spaceAfter=10)

story = []


def para(text, style=S_BODY):
    story.append(Paragraph(text, style))


def caption(text):
    story.append(Paragraph(text, S_CAPTION))


def table(headers, rows, col_widths=None, font_size=8.6):
    data = [headers] + [[str(v) for v in r] for r in rows]
    wrapped = [[Paragraph(str(v), ParagraphStyle(
        "cell", fontName="Helvetica-Bold" if i == 0 else "Helvetica",
        fontSize=font_size, leading=font_size + 3,
        textColor=WHITE if i == 0 else INK)) for v in row]
        for i, row in enumerate(data)]
    t = Table(wrapped, colWidths=col_widths, hAlign="LEFT")
    style = [
        ("BACKGROUND", (0, 0), (-1, 0), NAVY),
        ("GRID", (0, 0), (-1, -1), 0.4, BORDER),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LEFTPADDING", (0, 0), (-1, -1), 6),
        ("RIGHTPADDING", (0, 0), (-1, -1), 6),
    ]
    for r in range(1, len(data)):
        if r % 2 == 1:
            style.append(("BACKGROUND", (0, r), (-1, r), LIGHT))
    t.setStyle(TableStyle(style))
    story.append(t)
    story.append(Spacer(1, 8))
    return t


def chart(path, width_cm=15.8):
    with PILImage.open(path) as im:
        aspect = im.size[1] / im.size[0]
    story.append(Image(str(path), width=width_cm * cm,
                       height=width_cm * aspect * cm))


# ---------------------------------------------------------------------------
# TITLE
# ---------------------------------------------------------------------------
para("PayPal Holdings — Standalone Valuation and Fairness "
     "Assessment of the Reported Stripe/Advent Offer", S_TITLE)
para("Investment recommendation memorandum", S_SUB)
para("Shaswat Sharma  |  July 16, 2026", S_META)
story.append(HRFlowable(width="100%", thickness=0.8, color=BORDER,
                        spaceAfter=8))

# ---------------------------------------------------------------------------
# RECOMMENDATION — LEADS THE MEMO
# ---------------------------------------------------------------------------
para("Recommendation", S_H1)
para(
    "<b>Reject the reported $60.50 offer and hold out for a higher bid.</b> "
    "Every valuation method used here — a standalone discounted cash flow, trading "
    "comparables, and precedent payments-sector transactions — brackets a fair value range "
    "above the offer price, with the low end of that range ($64.88, precedent-implied) still "
    "roughly 7% above $60.50 and the base-case DCF ($93.65) more than 50% above it.")
para(
    "A fair-value range of roughly $65–$94 per share is supported across methods, with the "
    "$65–$77 zone the more conservative read once terminal-value sensitivity and comp-set "
    "quality are accounted for. $60.50 sits at the very bottom of that band, close to what a "
    "distressed-comparable multiple would imply rather than what a healthy-growth payments "
    "platform with expanding margins should command. The board should use the July 20 meeting "
    "to signal the price is inadequate rather than to open formal negotiations on these terms.")

table(
    ["Method", "Implied value / share", "vs. $60.50 offer"],
    [
        ["DCF (bear – bull)",
         f"${V['dcf_results']['bear']['value_per_share']:.2f} – ${V['dcf_results']['bull']['value_per_share']:.2f}",
         "+22% to +83%"],
        ["Trading comps (EV/EBITDA)",
         f"${V['comps_valuation']['ev_ebitda_ex_block']:.2f} – ${V['comps_valuation']['ev_ebitda_all']:.2f}",
         "+27% to +48%"],
        ["Precedent transactions",
         f"${V['precedent_valuation']['low']:.2f} – ${V['precedent_valuation']['high']:.2f}",
         "+7% to +27%"],
    ], col_widths=[6.2 * cm, 5.6 * cm, 4.0 * cm])

chart(CHARTS / "football_field.png")
caption("Figure 1. Fair-value ranges by method against the $60.50 offer and the "
        "$57.36 current price (2026-07-16).")

# ---------------------------------------------------------------------------
# SITUATION
# ---------------------------------------------------------------------------
para("Situation", S_H1)
para(
    "Reuters reported on July 14, 2026 that Stripe and Advent International had offered $60.50 "
    "per share, cash, for PayPal — roughly $53 billion, a 28% premium to PayPal's $47.37 close "
    "the day before. The offer is reportedly backed by about $50 billion in committed bank "
    "financing plus $17 billion of equity from Stripe, Advent, and Block combined. Stripe and "
    "Advent would hold the company jointly on an equal basis and have signaled no intent to "
    "break it up. None of this has been confirmed by PayPal, Stripe, or Advent; all three "
    "declined to comment when approached by reporters, and PayPal's board is reported to take "
    "the matter up around July 20.")
para(
    "The stock moved from $47.37 to $55.52 the day the story broke and traded at $57.36 as of "
    "midday July 16 — still roughly 5% below the reported offer, which reads as the market "
    "pricing in real completion risk rather than treating this as a done deal. The gap is wide "
    "enough that it is worth asking what the market is worried about, separately from what the "
    "offer is worth if the deal closes as reported.")
para(
    "The rationale reported in the press centers on Venmo — six straight quarters of "
    "double-digit payment-volume growth and a consumer wallet neither Stripe nor Block owns "
    "today — plus a stablecoin angle: Stripe's Bridge and Tempo infrastructure paired with "
    "PayPal's existing PYUSD token, pitched as a full-stack dollar-settlement business timed "
    "to recent U.S. stablecoin legislation. A combined entity is cited at roughly $3.7 trillion "
    "in annual payment volume. None of this is confirmed by either company; it is analyst and "
    "press framing, treated here as context rather than fact.")

# ---------------------------------------------------------------------------
# STANDALONE FINANCIAL PICTURE
# ---------------------------------------------------------------------------
para("PayPal standalone: a slower, more profitable business than three years ago", S_H1)
para(
    "Revenue growth has decelerated every year since 2023 — 8% to 7% to 4% — while non-GAAP "
    "operating margin has moved the other way, from 17.2% to 19.2%. Free cash flow has been "
    "uneven quarter to quarter but the underlying trend is a business that converts a growing "
    "share of revenue into cash even as top-line growth cools.")
table(
    ["", "FY2023", "FY2024", "FY2025", "Q1 2026"],
    [
        ["Net revenue ($M)", "29,771", "31,797", "33,172", "8,353"],
        ["Non-GAAP operating margin", "17.2%", "18.4%", "19.2%", "18.4%"],
        ["GAAP diluted EPS", "$3.84", "$3.99", "$5.41", "$1.21"],
        ["Non-GAAP diluted EPS", "$3.83", "$4.65", "$5.31", "$1.34"],
        ["Diluted shares (M)", "1,107", "1,039", "968", "920"],
    ], col_widths=[5.4 * cm, 2.6 * cm, 2.6 * cm, 2.6 * cm, 2.6 * cm])
chart(CHARTS / "revenue_margin_trend.png", width_cm=14.0)
caption("Figure 2. Revenue and non-GAAP operating margin, FY2023–FY2025. "
        "Source: PayPal 10-K filings.")
para(
    "Two things are worth flagging before any of this feeds a model. First, PayPal changed its "
    "own non-GAAP definition partway through 2024 — it now expenses stock-based compensation "
    "rather than adding it back — so FY2023 non-GAAP EPS is $3.83 on a comparable basis, not "
    "the $5.10 originally reported; mixing the two overstates growth. Second, diluted share "
    "count has fallen about 17% since FY2023 on the back of roughly $6 billion a year in "
    "buybacks, which means a meaningful share of the non-GAAP EPS growth shown above is "
    "arithmetic, not operating improvement. Guidance for FY2026 calls for GAAP EPS to decline "
    "mid-single digits and non-GAAP EPS to be roughly flat, which came in below the market's "
    "prior expectation and is the more useful signal of underlying momentum than the trailing "
    "EPS trend.")

# ---------------------------------------------------------------------------
# VALUATION — DCF
# ---------------------------------------------------------------------------
para("Discounted cash flow", S_H1)
para(
    "The DCF starts from FY2025 revenue and projects five years under three cases: a bear case "
    "that holds growth near the low end implied by FY2026 guidance and lets margin give back "
    "some ground; a base case with modest growth normalization and roughly 27 basis points of "
    "cumulative margin gain by year five from the transaction-margin initiatives management has "
    "already flagged; and a bull case built around Venmo monetization and stablecoin economics "
    "actually showing up in the numbers, still well short of the growth PayPal posted through 2021.")
table(
    ["Scenario", "5yr revenue CAGR", "Terminal margin", "Terminal growth", "Value / share"],
    [
        ["Bear", "1.8%", "17.5%", "2.0%", f"${V['dcf_results']['bear']['value_per_share']:.2f}"],
        ["Base", "4.2%", "19.5%", "2.5%", f"${V['dcf_results']['base']['value_per_share']:.2f}"],
        ["Bull", "5.9%", "20.5%", "3.0%", f"${V['dcf_results']['bull']['value_per_share']:.2f}"],
    ], col_widths=[2.6 * cm, 3.6 * cm, 3.4 * cm, 3.2 * cm, 3.0 * cm])
para(
    f"WACC of {V['assumptions']['wacc']*100:.2f}% is built from a "
    f"{V['assumptions']['risk_free_rate']*100:.2f}% risk-free rate, a beta of "
    f"{V['assumptions']['beta']}, a {V['assumptions']['erp']*100:.1f}% equity risk premium, and "
    "a 50-basis-point company-specific premium for the standalone execution and regulatory "
    "overhang PayPal is carrying right now — on top of, not instead of, the market beta already "
    "priced into the cost of equity. Terminal value is built on Gordon growth and cross-checked "
    "against a 9.0x exit EV/EBITDA multiple, which lands at "
    f"${V['dcf_exit_method_value_per_share']:.2f} on the base case — close enough to the "
    f"${V['dcf_results']['base']['value_per_share']:.2f} Gordon-growth figure to trust the "
    "terminal assumptions rather than treat them as a free variable.")
para(
    f"Terminal value runs {V['dcf_results']['bear']['tv_pct_of_ev']*100:.0f}% to "
    f"{V['dcf_results']['bull']['tv_pct_of_ev']*100:.0f}% of enterprise value across the three "
    "cases — high enough that the DCF should be read as a range shaped heavily by the "
    "discount-rate and terminal-growth assumptions, not as a precise point estimate. The "
    "sensitivity grid below shows how much the output moves on reasonable changes to either.")
chart(CHARTS / "dcf_sensitivity_heatmap.png", width_cm=14.0)
caption("Figure 3. Base-case value per share across WACC and terminal growth.")
para(
    "The more useful stress test: solving for the discount rate that makes the base case equal "
    f"the $60.50 offer returns roughly {V['wacc_crossover_to_offer_price']*100:.1f}% — about 370 "
    f"basis points above the {V['assumptions']['wacc']*100:.2f}% CAPM-implied WACC used here. "
    "Getting there requires either a beta well above PayPal's observed 1.33 or a company-specific "
    "risk premium far larger than the 50 basis points applied above. Neither is supported by the "
    "stock's actual trading history or by anything in the current deal reporting — which is a "
    "more direct way of saying the offer is priced for a business under more duress than the "
    "numbers show.")

rd = V["reverse_dcf_unaffected_price"]
para("What the pre-news price has to believe", S_H2)
para(
    "The obvious objection to a $93.65 base case is that the market priced PayPal at $47.37 the "
    "day before the story broke. Rather than assert the market was wrong, the model runs the "
    "question in reverse: holding everything else at base case, what does $47.37 imply if only "
    "one assumption moves? Each answer sits at an extreme the filings don't support.")
table(
    ["Lever (one at a time)", "Base case", f"Implied by ${rd['unaffected_price']:.2f}", "Reality check"],
    [
        ["Discount rate (WACC)", f"{V['assumptions']['wacc']*100:.2f}%",
         f"{rd['implied_wacc']*100:.1f}%",
         "No investment-grade payments platform prices at ~17%"],
        ["Revenue growth (constant, 5yr)", "3.5–4.5%/yr",
         f"{rd['implied_const_revenue_growth']*100:.1f}%/yr",
         "Revenue grew +4% in FY2025; guidance is for growth"],
        ["Terminal non-GAAP op. margin", "19.5%",
         f"{rd['implied_terminal_margin']*100:.1f}%",
         "Margin has expanded three straight years, to 19.2%"],
    ], col_widths=[4.4 * cm, 2.6 * cm, 3.2 * cm, 5.6 * cm])
para(
    "The more economical reading is that $47.37 was a sentiment floor — a multiple-compression "
    "and uncertainty regime — rather than an intrinsic-value anchor, which matters for the deal "
    "math because a 28% premium measured off a sentiment floor can still land well below "
    "intrinsic value. The honest counter-reading also belongs on the record: if the market's "
    "implied ~17% required return reflects real information this model cannot see, the DCF here "
    "is too high. That risk is logged in the limitations section rather than modeled away.")

# ---------------------------------------------------------------------------
# VALUATION — COMPS & PRECEDENT
# ---------------------------------------------------------------------------
para("Relative valuation: comps and precedent transactions", S_H1)
para(
    "PayPal's trailing EBITDA margin is 19.5% — roughly half of Fiserv (39.7%), Global Payments "
    "(44.2%), and Adyen (52.6%). That gap means an EV/Revenue multiple borrowed from any of "
    "those three overstates PayPal's value by construction, since EV/Revenue implicitly assumes "
    "a comparable margin structure and PayPal's is structurally lower. EV/EBITDA is used as the "
    "primary metric here for that reason; EV/Revenue is shown in the underlying data only as a "
    "reference, not as an input to the recommendation. Block is excluded from the peer median "
    "for the same kind of reason in the other direction — it trades at 31.6x EV/EBITDA on the "
    "lowest margin in the set, a valuation driven by its Bitcoin holdings and crypto-adjacent "
    "narrative rather than payments economics comparable to PayPal's.")
chart(CHARTS / "comps_margin_multiple.png", width_cm=14.0)
caption("Figure 4. EV/EBITDA against EBITDA margin, comp set. "
        "Source: stockanalysis.com, 2026-07-16.")
para(
    "The ex-Block peer median of 10.1x EV/EBITDA applied to PayPal's trailing EBITDA implies "
    f"${V['comps_valuation']['ev_ebitda_ex_block']:.2f} per share; including Block pulls the "
    f"median to 11.8x and ${V['comps_valuation']['ev_ebitda_all']:.2f}. The ex-Block figure is "
    "the more defensible of the two given the margin argument above.")
para(
    "Precedent transactions bracket by target quality rather than average blindly. Global "
    "Payments' 2025 repurchase of Worldpay at 8.5x — the same asset GTCR bought at 9.8–10.4x in "
    "2023, re-traded lower as competitive pressure from Adyen and Stripe visibly weighed on the "
    "business — sets a mature/compressed floor. EVO Payments (10.0x, ~40% premium, genuine "
    "double-digit growth) and the growth-basis read on the 2023 Worldpay/GTCR deal set a "
    "healthy-growth ceiling around 10.1x. Nuvei's 14x is shown separately: the multiple looks "
    "high only because it was applied to earnings already depressed by a short-seller report and "
    "guidance cuts that had cut the stock roughly 75% from its highs, and it isn't used in the "
    "primary bracket for that reason. The 8.5x–10.1x range implies "
    f"${V['precedent_valuation']['low']:.2f} to ${V['precedent_valuation']['high']:.2f} per share.")

# ---------------------------------------------------------------------------
# FINANCING & DEAL ECONOMICS
# ---------------------------------------------------------------------------
para("Financing structure", S_H1)
su = V["sources_uses"]
para(
    "The reported financing — $50 billion of committed debt plus $17 billion of sponsor/"
    "strategic equity, $67 billion combined — roughly covers what the deal would actually "
    "require: the $60.50 equity purchase price on an estimated 890 million fully diluted "
    "shares, refinancing PayPal's existing $11.6 billion of debt, and an assumed 1% of deal "
    "value in transaction costs, for total uses of about $66.0 billion. That leaves roughly "
    "$1.0 billion of headroom — not a wide margin, but the reported financing at least "
    "reconciles to the deal math rather than falling short of it.")
table(
    ["Sources", "$M"],
    [
        ["New debt financing (reported)",
         f"{su['sources']['New debt financing (reported)']:,.0f}"],
        ["Sponsor/strategic equity (reported combined)",
         f"{su['sources']['Sponsor/strategic equity (Stripe + Advent + Block, reported combined)']:,.0f}"],
        ["Total sources", f"{su['sources']['Total sources']:,.0f}"],
    ], col_widths=[10.6 * cm, 3.2 * cm])
table(
    ["Uses", "$M"],
    [
        ["Equity purchase price (~890M shares x $60.50)",
         f"{su['uses']['Equity purchase price ($60.50 x ~890M fully diluted shares)']:,.0f}"],
        ["Refinancing of existing PayPal debt",
         f"{su['uses']['Refinancing of existing PayPal debt']:,.0f}"],
        ["Estimated transaction fees (1.0% of deal value, assumption)",
         f"{su['uses']['Estimated transaction fees (assumption: 1.0% of deal value)']:,.0f}"],
        ["Total uses", f"{su['uses']['Total uses']:,.0f}"],
    ], col_widths=[10.6 * cm, 3.2 * cm])
para(
    "No individual Stripe/Advent/Block equity split and no named lenders appear anywhere in "
    "current reporting, so the split above is treated as a single combined pool. Standard "
    "accretion/dilution analysis is not attempted: Stripe is privately held and does not "
    "disclose the revenue, margin, or share data an accretion/dilution build requires. That is "
    "a real limitation on how completely this deal's economics can be assessed from the "
    "acquirer's side, not a gap to paper over with assumed figures.")
para(
    "The strategic case — pairing PayPal's roughly 430 million consumer accounts with Stripe "
    "and Block's merchant-side networks, and combining PYUSD with Stripe's Bridge and Tempo "
    "stablecoin infrastructure — is plausible on the numbers reported, but it is press and "
    "analyst framing, not a disclosed synergy estimate from either company, and is treated here "
    "as directional context rather than a valuation input.")

# ---------------------------------------------------------------------------
# RISKS
# ---------------------------------------------------------------------------
para("Risks to this recommendation", S_H1)
para(
    "Antitrust is the largest open question. Analysts cited in the coverage put a combined "
    "Stripe-PayPal entity's share of global online payment volume as high as 65% by some "
    "measures, and floated forced divestiture of Braintree or Venmo as a plausible regulatory "
    "remedy — either of which would materially change the value of what PayPal shareholders are "
    "actually being asked to accept or reject. No FTC or DOJ signal has surfaced yet, which is "
    "unremarkable given the deal isn't even formally acknowledged, but a rejection-and-hold-out "
    "strategy assumes a second bid arrives before regulatory scrutiny becomes the dominant issue "
    "either way.")
para(
    "Financing risk sits on top of that: $50 billion of committed bank debt in a single deal is "
    "large by any standard, and nothing in current reporting names the lenders or the terms. "
    "Deal-completion risk is arguably already priced by the market — the stock trading 5% below "
    "the offer is a reasonable proxy for how much completion risk investors are assigning today, "
    "separate from any view on fair value if the deal does close. Integration risk is harder to "
    "quantify from the outside without Stripe's financials, but combining two large-scale "
    "payments platforms under new, unproven joint ownership is not a low-complexity exercise.")
para(
    "Holding out for a higher price is not risk-free either: if no competing or improved bid "
    "materializes, PayPal shareholders are left holding a stock that closed at $47.37 the day "
    "before this story broke.")

# ---------------------------------------------------------------------------
# LIMITATIONS
# ---------------------------------------------------------------------------
para("What this analysis does not cover", S_H1)
para(
    "Every deal-specific figure here — price, financing split, timeline, board response — comes "
    "from reporting attributed to sources familiar with the matter, not from a confirmed filing "
    "or statement by PayPal, Stripe, or Advent; treat all of it as provisional until one of the "
    "three parties goes on record. Accretion/dilution to a combined entity cannot be computed "
    "because Stripe does not disclose financials. The precedent set is four deals, and one of "
    "them (Nuvei) is explicitly excluded from the primary bracket for the reasons above — a "
    "small sample by design, not by omission. And the situation is live: PayPal's board meets "
    "around July 20, and anything from a formal rejection to a revised bid could change the "
    "picture in the time it takes to finish reading this.")

# ---------------------------------------------------------------------------
# BUILD
# ---------------------------------------------------------------------------
out = ROOT / "reports" / "investment_recommendation_memo.pdf"
doc = SimpleDocTemplate(
    str(out), pagesize=A4,
    topMargin=2.0 * cm, bottomMargin=2.0 * cm,
    leftMargin=2.2 * cm, rightMargin=2.2 * cm,
    title="PayPal Holdings — Standalone Valuation and Fairness Assessment "
          "of the Reported Stripe/Advent Offer",
    author="Shaswat Sharma",
    subject="M&A fairness valuation",
    creator="Shaswat Sharma",
)
doc.build(story)
print(f"Saved {out.name} ({out.stat().st_size:,} bytes)")
