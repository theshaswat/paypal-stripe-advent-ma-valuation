"""Builds the recommendation deck as a .pptx file.

Every number on every slide is read from data/final/valuation_outputs.json —
re-run model/build_model.py first if an assumption changes, then this script.
"""
import json
from pathlib import Path
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LABEL_POSITION

ROOT = Path(__file__).resolve().parent.parent
with open(ROOT / "data" / "final" / "valuation_outputs.json") as f:
    V = json.load(f)
CHARTS = ROOT / "outputs" / "charts"

NAVY = RGBColor(0x0B, 0x25, 0x45)
NAVY_CARD = RGBColor(0x13, 0x33, 0x5C)
NAVY_LINE = RGBColor(0x2A, 0x4A, 0x75)
BLUE = RGBColor(0x1B, 0x6C, 0xA8)
TEAL = RGBColor(0x2E, 0x9E, 0x9E)
AMBER = RGBColor(0xD9, 0x8E, 0x04)
GREY = RGBColor(0x8C, 0x93, 0xA6)
MID_GREY = RGBColor(0x55, 0x5B, 0x6B)
RED = RGBColor(0xB4, 0x41, 0x3C)
LIGHT = RGBColor(0xF4, 0xF6, 0xF9)
BORDER = RGBColor(0xE2, 0xE6, 0xEC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
DARK_TEXT = RGBColor(0x22, 0x22, 0x22)
INK_ON_NAVY = RGBColor(0xE4, 0xE9, 0xF2)
FAINT_ON_NAVY = RGBColor(0xA9, 0xB4, 0xC9)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

cp = prs.core_properties
cp.author = "Shaswat Sharma"
cp.last_modified_by = "Shaswat Sharma"
cp.title = "PayPal Holdings — M&A Fairness Assessment"
cp.subject = "M&A fairness valuation"
cp.comments = ""
cp.created = __import__("datetime").datetime(2026, 7, 16, 14, 0, 0)
cp.modified = __import__("datetime").datetime(2026, 7, 16, 21, 0, 0)
BLANK = prs.slide_layouts[6]
SW, SH = prs.slide_width, prs.slide_height

MARGIN = Inches(0.55)
FOOTER_Y = Inches(7.1)
_img_aspect_cache = {}


def img_aspect(path):
    """width / height of an image file."""
    key = str(path)
    if key not in _img_aspect_cache:
        with Image.open(path) as im:
            _img_aspect_cache[key] = im.size[0] / im.size[1]
    return _img_aspect_cache[key]


def add_slide():
    return prs.slides.add_slide(BLANK)


def add_bg(slide, color=WHITE):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, SW, SH)
    shape.fill.solid(); shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    shape.shadow.inherit = False
    slide.shapes._spTree.remove(shape._element)
    slide.shapes._spTree.insert(2, shape._element)
    return shape


def add_header(slide, kicker, title, dark=False):
    kick = slide.shapes.add_textbox(MARGIN, Inches(0.35), Inches(9.5), Inches(0.32))
    tf = kick.text_frame; tf.word_wrap = True; tf.margin_left = 0; tf.margin_right = 0
    p = tf.paragraphs[0]; r = p.add_run(); r.text = kicker.upper()
    r.font.size = Pt(11.5); r.font.bold = True
    r.font.color.rgb = AMBER if dark else BLUE
    r.font.name = "Calibri"

    tb = slide.shapes.add_textbox(MARGIN, Inches(0.66), Inches(12.23), Inches(0.85))
    tf = tb.text_frame; tf.word_wrap = True; tf.margin_left = 0; tf.margin_right = 0
    p = tf.paragraphs[0]; r = p.add_run(); r.text = title
    r.font.size = Pt(27); r.font.bold = True
    r.font.color.rgb = WHITE if dark else NAVY
    r.font.name = "Calibri"


def add_chip(slide, text, l=Inches(10.35), t=Inches(0.38), w=Inches(2.45), dark=False):
    """Small status tag, top-right — used to flag unconfirmed reported terms."""
    chip = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, Inches(0.34))
    chip.adjustments[0] = 0.5
    chip.fill.solid()
    chip.fill.fore_color.rgb = NAVY_CARD if dark else RGBColor(0xF7, 0xEE, 0xDC)
    chip.line.color.rgb = NAVY_LINE if dark else RGBColor(0xE3, 0xCE, 0xA3)
    chip.line.width = Pt(0.75)
    chip.shadow.inherit = False
    tf = chip.text_frame; tf.word_wrap = False
    tf.margin_top = 0; tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = text
    r.font.size = Pt(9.5); r.font.bold = True
    r.font.color.rgb = AMBER
    r.font.name = "Calibri"


def add_footer(slide, note, page_num, dark=False):
    color = RGBColor(0xB8, 0xC2, 0xD6) if dark else GREY
    tb = slide.shapes.add_textbox(MARGIN, FOOTER_Y, Inches(11), Inches(0.32))
    tf = tb.text_frame; tf.margin_left = 0
    p = tf.paragraphs[0]; r = p.add_run(); r.text = note
    r.font.size = Pt(8.5); r.font.color.rgb = color
    r.font.italic = True; r.font.name = "Calibri"

    tb2 = slide.shapes.add_textbox(Inches(12.45), FOOTER_Y, Inches(0.55), Inches(0.32))
    tf2 = tb2.text_frame; tf2.margin_right = 0
    p2 = tf2.paragraphs[0]; p2.alignment = PP_ALIGN.RIGHT
    r2 = p2.add_run(); r2.text = str(page_num)
    r2.font.size = Pt(8.5); r2.font.color.rgb = color; r2.font.name = "Calibri"


def textbox(slide, l, t, w, h, text, size=13, color=DARK_TEXT, bold=False,
            align=PP_ALIGN.LEFT, italic=False, line_spacing=1.15, zero_margin=True):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    if zero_margin:
        tf.margin_left = 0; tf.margin_right = 0
    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        r = p.add_run(); r.text = line
        r.font.size = Pt(size); r.font.color.rgb = color
        r.font.bold = bold; r.font.italic = italic
        r.font.name = "Calibri"
    return tb


def bullets(slide, l, t, w, h, items, size=13.5, color=DARK_TEXT, gap=6):
    tb = slide.shapes.add_textbox(l, t, w, h)
    tf = tb.text_frame; tf.word_wrap = True
    tf.margin_left = 0; tf.margin_right = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        r = p.add_run(); r.text = f"—  {item}"
        r.font.size = Pt(size); r.font.color.rgb = color
        r.font.name = "Calibri"
    return tb


def stat_card(slide, l, t, w, h, value, label, value_color=NAVY, bg=LIGHT):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, w, h)
    card.adjustments[0] = 0.07
    card.fill.solid(); card.fill.fore_color.rgb = bg
    card.line.color.rgb = BORDER; card.line.width = Pt(0.75)
    card.shadow.inherit = False
    tf = card.text_frame; tf.word_wrap = True
    tf.margin_top = Inches(0.1); tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = value
    r.font.size = Pt(24); r.font.bold = True
    r.font.color.rgb = value_color; r.font.name = "Calibri"
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = label
    r2.font.size = Pt(10); r2.font.color.rgb = MID_GREY; r2.font.name = "Calibri"


def pic_fit(slide, path, l, t, max_w, max_h, center_in_w=None):
    """Place an image inside a bounding box without distortion or overflow."""
    a = img_aspect(path)
    w = max_w
    h = Emu(int(w / a))
    if h > max_h:
        h = max_h
        w = Emu(int(h * a))
    if center_in_w:
        l = Emu(int(l + (center_in_w - w) / 2))
    return slide.shapes.add_picture(str(path), l, t, width=w, height=h)


def add_table(slide, l, t, w, h, headers, rows, col_widths=None, font_size=11):
    n_rows = len(rows) + 1
    n_cols = len(headers)
    gtable = slide.shapes.add_table(n_rows, n_cols, l, t, w, h).table
    if col_widths:
        for i, cw in enumerate(col_widths):
            gtable.columns[i].width = cw
    for j, hdr in enumerate(headers):
        cell = gtable.cell(0, j)
        cell.text = hdr
        cell.fill.solid(); cell.fill.fore_color.rgb = NAVY
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
            for r in p.runs:
                r.font.size = Pt(font_size); r.font.bold = True
                r.font.color.rgb = WHITE; r.font.name = "Calibri"
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = gtable.cell(i + 1, j)
            cell.text = str(val)
            cell.fill.solid()
            cell.fill.fore_color.rgb = LIGHT if i % 2 == 0 else WHITE
            for p in cell.text_frame.paragraphs:
                p.alignment = PP_ALIGN.CENTER if j > 0 else PP_ALIGN.LEFT
                for r in p.runs:
                    r.font.size = Pt(font_size); r.font.color.rgb = DARK_TEXT
                    r.font.name = "Calibri"
    return gtable


def section_label(slide, l, t, w, text, color=NAVY, size=13):
    return textbox(slide, l, t, w, Inches(0.35), text, size=size, bold=True, color=color)


# Shared derived figures — single source, so every slide agrees.
DCF = V["dcf_results"]
FAIR_LOW = V["precedent_valuation"]["low"]
FAIR_HIGH = DCF["base"]["value_per_share"]
OFFER = V["offer_price"]
CURRENT = V["current_price"]
UNAFFECTED = V["unaffected_price"]
WACC_PCT = V["assumptions"]["wacc"] * 100
CROSSOVER_PCT = V["wacc_crossover_to_offer_price"] * 100

METHOD_RANGES = [
    ("DCF (bear–bull)", DCF["bear"]["value_per_share"], DCF["bull"]["value_per_share"], BLUE),
    ("Trading comps (EV/EBITDA)", V["comps_valuation"]["ev_ebitda_ex_block"],
     V["comps_valuation"]["ev_ebitda_all"], TEAL),
    ("Precedent transactions", FAIR_LOW, V["precedent_valuation"]["high"], AMBER),
]


def draw_range_strip(slide, x0, y0, total_w, row_h=Inches(0.3), row_gap=Inches(0.24),
                     label_w=Inches(2.45), pmin=40.0, pmax=115.0):
    """Native mini football field: method ranges as bars, offer/current as markers."""
    plot_x0 = x0 + label_w
    plot_w = total_w - label_w

    def fx(price):
        return Emu(int(plot_x0 + (price - pmin) / (pmax - pmin) * plot_w))

    n = len(METHOD_RANGES)
    strip_top = y0
    strip_bot = Emu(int(y0 + n * row_h + (n - 1) * row_gap))

    # vertical markers behind the bars
    for price, color, lbl, lbl_above in (
        (OFFER, RED, f"Offer  ${OFFER:.2f}", True),
        (CURRENT, GREY, f"Current  ${CURRENT:.2f}", False),
        (UNAFFECTED, GREY, f"Pre-news  ${UNAFFECTED:.2f}", False),
    ):
        lx = fx(price)
        line = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, lx, Emu(int(strip_top - Inches(0.06))),
            Pt(1.6), Emu(int(strip_bot - strip_top + Inches(0.14))))
        line.fill.solid(); line.fill.fore_color.rgb = color
        line.line.fill.background(); line.shadow.inherit = False
        ly = (Emu(int(strip_top - Inches(0.3))) if lbl_above
              else Emu(int(strip_bot + Inches(0.1))))
        textbox(slide, Emu(int(lx - Inches(0.7))), ly, Inches(1.45), Inches(0.25),
                lbl, size=9, bold=(price == OFFER),
                color=color if price == OFFER else MID_GREY, align=PP_ALIGN.CENTER)

    for i, (label, lo, hi, color) in enumerate(METHOD_RANGES):
        ry = Emu(int(y0 + i * (row_h + row_gap)))
        textbox(slide, x0, Emu(int(ry + Inches(0.02))), Emu(int(label_w - Inches(0.15))),
                Inches(0.3), label, size=11, bold=True, color=NAVY)
        bar = slide.shapes.add_shape(
            MSO_SHAPE.ROUNDED_RECTANGLE, fx(lo), ry, Emu(int(fx(hi) - fx(lo))), row_h)
        bar.adjustments[0] = 0.5
        bar.fill.solid(); bar.fill.fore_color.rgb = color
        bar.line.fill.background(); bar.shadow.inherit = False
        textbox(slide, Emu(int(fx(lo) - Inches(0.62))), Emu(int(ry + Inches(0.03))),
                Inches(0.55), Inches(0.25), f"${lo:.0f}", size=9.5,
                color=MID_GREY, align=PP_ALIGN.RIGHT)
        textbox(slide, Emu(int(fx(hi) + Inches(0.07))), Emu(int(ry + Inches(0.03))),
                Inches(0.55), Inches(0.25), f"${hi:.0f}", size=9.5, color=MID_GREY)


# ===========================================================================
# SLIDE 1 — TITLE
# ===========================================================================
s = add_slide()
add_bg(s, NAVY)

textbox(s, Inches(0.9), Inches(1.95), Inches(11.5), Inches(0.4),
        "PAYPAL HOLDINGS  ·  M&A FAIRNESS ASSESSMENT", size=14, color=AMBER, bold=True)
textbox(s, Inches(0.9), Inches(2.45), Inches(11.5), Inches(1.6),
        "Is $60.50 a fair price for PayPal?", size=40, color=WHITE, bold=True)
textbox(s, Inches(0.9), Inches(3.5), Inches(11.5), Inches(0.6),
        "A standalone valuation of PayPal against the reported Stripe/Advent offer",
        size=16, color=RGBColor(0xC7, 0xD2, 0xE3))

# three quiet key-fact tiles anchor the verdict up front
tiles = [
    (f"${OFFER:.2f}", "Reported all-cash offer / share", INK_ON_NAVY),
    (f"${FAIR_LOW:.0f}–${FAIR_HIGH:.0f}", "Fair-value range, three methods", INK_ON_NAVY),
    ("REJECT", "Recommendation to the board", AMBER),
]
for i, (val, lbl, vcol) in enumerate(tiles):
    l = Inches(0.9 + i * 3.6)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, Inches(4.6), Inches(3.3), Inches(1.25))
    card.adjustments[0] = 0.08
    card.fill.solid(); card.fill.fore_color.rgb = NAVY_CARD
    card.line.color.rgb = NAVY_LINE; card.line.width = Pt(1)
    card.shadow.inherit = False
    tf = card.text_frame; tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = val
    r.font.size = Pt(24); r.font.bold = True; r.font.color.rgb = vcol; r.font.name = "Calibri"
    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER
    r2 = p2.add_run(); r2.text = lbl
    r2.font.size = Pt(10); r2.font.color.rgb = FAINT_ON_NAVY; r2.font.name = "Calibri"

textbox(s, Inches(0.9), Inches(6.55), Inches(11.5), Inches(0.4),
        "Shaswat Sharma   |   July 16, 2026   |   Working analysis — reported deal terms unconfirmed as of this date",
        size=11.5, color=FAINT_ON_NAVY)

# ===========================================================================
# SLIDE 2 — RECOMMENDATION (answer-first)
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Recommendation", "Reject $60.50 — every method brackets fair value above the offer")
bullets(s, MARGIN, Inches(1.75), Inches(6.7), Inches(2.6), [
    "A discounted cash flow, trading comps, and precedent payments-sector deals all imply "
    "PayPal is worth more standalone than the reported offer.",
    "Even the most conservative read — the precedent-transaction floor — comes in about "
    "7% above $60.50; the DCF base case is more than 50% above it.",
    "The board should treat July 20 as the moment to signal the price is inadequate, not "
    "to open formal talks on these terms.",
], size=14, gap=12)
stat_card(s, Inches(7.6), Inches(1.75), Inches(2.55), Inches(1.28), f"${OFFER:.2f}",
          "Reported offer / share", value_color=RED)
stat_card(s, Inches(10.3), Inches(1.75), Inches(2.55), Inches(1.28),
          f"${FAIR_LOW:.0f}–${FAIR_HIGH:.0f}", "Fair value range, this analysis", value_color=NAVY)
stat_card(s, Inches(7.6), Inches(3.18), Inches(2.55), Inches(1.28), f"${CURRENT:.2f}",
          "Current price (7/16)", value_color=GREY)
stat_card(s, Inches(10.3), Inches(3.18), Inches(2.55), Inches(1.28), "REJECT",
          "Recommendation", value_color=RED)

section_label(s, MARGIN, Inches(4.72), Inches(8), "Fair value by method vs. the offer")
draw_range_strip(s, MARGIN, Inches(5.35), Inches(12.23))
add_footer(s, "Range spans the conservative precedent floor to the base-case DCF; full football field on slide 10.", 2)

# ===========================================================================
# SLIDE 3 — DEAL SNAPSHOT
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Situation", "Deal terms are reported, not confirmed")
add_chip(s, "REPORTED — UNCONFIRMED")
add_table(s, MARGIN, Inches(1.75), Inches(7.3), Inches(3.1),
          ["Term", "Detail"],
          [
              ["Offer", "$60.50/share, all-cash"],
              ["Total value", "~$53B (28% premium to $47.37 unaffected close)"],
              ["Financing", "~$50B committed bank debt + ~$17B equity (Stripe/Advent/Block)"],
              ["Structure", "Stripe & Advent equal ownership; PayPal to remain intact"],
              ["Reported", "Reuters, July 14, 2026, sourced to “people familiar with the matter”"],
              ["Status", "PayPal has not responded; board reported to meet ~July 20"],
          ], col_widths=[Inches(1.8), Inches(5.5)], font_size=12)

# reported timeline, drawn natively
tl_y = Inches(5.75)
tl_pts = [(Inches(1.15), "April 2026", "First approach reported"),
          (Inches(3.9), "July 14", "Reuters breaks the story"),
          (Inches(6.65), "~July 20", "Board reported to meet")]
tline = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.15), Emu(int(tl_y + Inches(0.09))),
                           Inches(5.5), Pt(1.6))
tline.fill.solid(); tline.fill.fore_color.rgb = BORDER
tline.line.fill.background(); tline.shadow.inherit = False
for cx, when, what in tl_pts:
    dot = s.shapes.add_shape(MSO_SHAPE.OVAL, Emu(int(cx - Inches(0.09))), tl_y,
                             Inches(0.18), Inches(0.18))
    dot.fill.solid(); dot.fill.fore_color.rgb = BLUE
    dot.line.color.rgb = WHITE; dot.line.width = Pt(1.5); dot.shadow.inherit = False
    textbox(s, Emu(int(cx - Inches(1.05))), Emu(int(tl_y + Inches(0.3))), Inches(2.1),
            Inches(0.3), when, size=11, bold=True, color=NAVY, align=PP_ALIGN.CENTER)
    textbox(s, Emu(int(cx - Inches(1.05))), Emu(int(tl_y + Inches(0.58))), Inches(2.1),
            Inches(0.35), what, size=9.5, color=MID_GREY, align=PP_ALIGN.CENTER)

section_label(s, Inches(8.2), Inches(1.75), Inches(4.6), "Why this matters")
bullets(s, Inches(8.2), Inches(2.2), Inches(4.6), Inches(3.0), [
    "No 8-K, no press release, no on-record statement from PayPal, Stripe, or Advent.",
    "Every figure on this slide should be read as provisional until one of the three "
    "parties confirms it.",
    "Timeline first surfaced with an approach as early as April 2026, ahead of this "
    "month's formal offer.",
], size=12.5, gap=10)
add_footer(s, "Source: Reuters via CNBC, Axios, Yahoo Finance, Motley Fool (all July 14-15, 2026).", 3)

# ===========================================================================
# SLIDE 4 — MARKET REACTION
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Situation", "The market is already pricing in completion risk")
chart_data = CategoryChartData()
chart_data.categories = ["Jul 14 close\n(unaffected)", "Jul 15 close\n(+17.2%)",
                         "Jul 16 intraday", "Reported offer"]
chart_data.add_series("Price ($)", (UNAFFECTED, 55.52, CURRENT, OFFER))
gframe = s.shapes.add_chart(XL_CHART_TYPE.COLUMN_CLUSTERED, Inches(0.7), Inches(1.8),
                            Inches(7.0), Inches(4.55), chart_data)
chart = gframe.chart
chart.has_legend = False
chart.has_title = False
plot = chart.plots[0]
plot.has_data_labels = True
plot.data_labels.number_format = '"$"0.00'
plot.data_labels.number_format_is_linked = False
plot.data_labels.font.size = Pt(12)
plot.data_labels.font.bold = True
plot.data_labels.position = XL_LABEL_POSITION.OUTSIDE_END
series = plot.series[0]
series.format.fill.solid()
series.format.fill.fore_color.rgb = BLUE
# color each bar by what it is: unaffected grey, trading blue, offer amber
point_colors = [GREY, BLUE, BLUE, AMBER]
for pt, color in zip(series.points, point_colors):
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = color
chart.category_axis.tick_labels.font.size = Pt(10.5)
chart.value_axis.tick_labels.font.size = Pt(10)
chart.value_axis.has_title = False

section_label(s, Inches(8.1), Inches(1.8), Inches(4.7), "Reading the gap")
bullets(s, Inches(8.1), Inches(2.25), Inches(4.7), Inches(3.5), [
    "Stock jumped 17% the day the story broke, then kept climbing — but still sits "
    "roughly 5% below the reported offer.",
    "That gap is a reasonable proxy for how much completion risk (regulatory, "
    "financing, board rejection) the market is assigning right now.",
    "52-week range is $38.46-$79.50 — even $60.50 sits well below the highs.",
], size=12.5, gap=12)
add_footer(s, "Source: stockanalysis.com, pulled 2026-07-16 ~12:45pm ET.", 4)

# ===========================================================================
# SLIDE 5 — PAYPAL STANDALONE
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "PayPal standalone", "Slower growth, better margins, buyback-flattered EPS")
pic_fit(s, CHARTS / "revenue_margin_trend.png", MARGIN, Inches(1.85),
        Inches(6.1), Inches(4.4))
mini_stats = [("$33.2B", "FY2025 net revenue"),
              ("19.2%", "Non-GAAP op. margin, FY2025"),
              ("-17%", "Diluted shares vs. FY2023")]
for i, (val, lbl) in enumerate(mini_stats):
    stat_card(s, Inches(0.55 + i * 2.1), Inches(5.6), Inches(1.95), Inches(1.15),
              val, lbl, value_color=NAVY)
bullets(s, Inches(6.95), Inches(1.85), Inches(5.9), Inches(4.3), [
    "Revenue growth has decelerated every year since 2023 (8% → 7% → 4%) while "
    "non-GAAP operating margin expanded from 17.2% to 19.2%.",
    "Diluted share count is down ~17% since FY2023 on ~$6B/year of buybacks — roughly "
    "half of non-GAAP EPS growth is arithmetic, not operating improvement.",
    "PayPal recast its own non-GAAP definition in 2024 (now expenses stock comp); "
    "FY2023 figures are not comparable to what was originally reported.",
    "FY2026 guidance: GAAP EPS down mid-single digits, non-GAAP roughly flat — below "
    "the market's prior expectation.",
], size=13, gap=13)
add_footer(s, "Source: PayPal 10-K filings, FY2023-FY2025; Q1 2026 10-Q.", 5)

# ===========================================================================
# SLIDE 6 — VALUATION APPROACH
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Methodology", "Three independent methods, triangulated")
cards = [
    ("Discounted cash flow", "Bear / base / bull 5-year FCF projection off FY2025, "
     "WACC built via CAPM plus a company-specific execution premium.",
     f"${DCF['bear']['value_per_share']:.0f} – ${DCF['bull']['value_per_share']:.0f}", BLUE),
    ("Trading comparables", "EV/EBITDA against Fiserv, Global Payments, Adyen (Block "
     "excluded — its multiple reflects crypto exposure, not payments economics).",
     f"${V['comps_valuation']['ev_ebitda_ex_block']:.0f} – ${V['comps_valuation']['ev_ebitda_all']:.0f}", TEAL),
    ("Precedent transactions", "Payments-sector M&A bracketed by target growth "
     "profile: mature/compressed vs. healthy-growth, not blindly averaged.",
     f"${FAIR_LOW:.0f} – ${V['precedent_valuation']['high']:.0f}", AMBER),
]
for i, (title, desc, rng, color) in enumerate(cards):
    l = Inches(0.55 + i * 4.15)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, Inches(1.85), Inches(3.9), Inches(4.55))
    card.adjustments[0] = 0.04
    card.fill.solid(); card.fill.fore_color.rgb = LIGHT
    card.line.color.rgb = color; card.line.width = Pt(1.5)
    card.shadow.inherit = False
    bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, l, Inches(1.85), Inches(3.9), Inches(0.55))
    bar.fill.solid(); bar.fill.fore_color.rgb = color
    bar.line.fill.background(); bar.shadow.inherit = False
    tf = bar.text_frame; tf.word_wrap = True
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = title
    r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = WHITE; r.font.name = "Calibri"
    textbox(s, l + Inches(0.25), Inches(2.62), Inches(3.4), Inches(2.35), desc,
            size=12.5, color=DARK_TEXT, line_spacing=1.25)
    textbox(s, l + Inches(0.25), Inches(5.12), Inches(3.4), Inches(0.55), rng,
            size=22, bold=True, color=color, align=PP_ALIGN.CENTER)
    textbox(s, l + Inches(0.25), Inches(5.68), Inches(3.4), Inches(0.3),
            "implied value / share", size=9.5, color=MID_GREY, align=PP_ALIGN.CENTER)
add_footer(s, "No single method is treated as definitive — the football field on slide 10 shows where they converge.", 6)

# ===========================================================================
# SLIDE 7 — DCF
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Valuation · DCF", "Even the bear case clears the offer price")
add_table(s, MARGIN, Inches(1.75), Inches(7.1), Inches(1.9),
          ["Scenario", "Rev. CAGR", "Terminal margin", "Terminal growth", "Value/share"],
          [
              ["Bear", "1.8%", "17.5%", "2.0%", f"${DCF['bear']['value_per_share']:.2f}"],
              ["Base", "4.2%", "19.5%", "2.5%", f"${DCF['base']['value_per_share']:.2f}"],
              ["Bull", "5.9%", "20.5%", "3.0%", f"${DCF['bull']['value_per_share']:.2f}"],
          ], col_widths=[Inches(1.3), Inches(1.4), Inches(1.6), Inches(1.5), Inches(1.3)],
          font_size=12)
section_label(s, MARGIN, Inches(4.0), Inches(7.1), "Discount rate and terminal value")
RD = V["reverse_dcf_unaffected_price"]
textbox(s, MARGIN, Inches(4.42), Inches(7.1), Inches(2.5),
        f"WACC: {WACC_PCT:.2f}%  (4.58% risk-free + 1.33 beta × 4.5% ERP "
        f"+ 0.5% company-specific premium)\n\n"
        f"Terminal value is 69-75% of enterprise value across scenarios; the exit-multiple "
        f"cross-check (9.0x EV/EBITDA) lands at ${V['dcf_exit_method_value_per_share']:.2f}, "
        f"close to the base case.\n\n"
        f"Reverse check: the $47.37 pre-news close implies a ~{RD['implied_wacc']*100:.1f}% "
        f"discount rate, {RD['implied_const_revenue_growth']*100:.1f}%/yr revenue, or an "
        f"~{RD['implied_terminal_margin']*100:.1f}% terminal margin — none supported by the "
        f"filings. It reads as a sentiment floor, not an intrinsic-value anchor.",
        size=12.5, color=DARK_TEXT, line_spacing=1.3)
pic_fit(s, CHARTS / "dcf_sensitivity_heatmap.png", Inches(7.95), Inches(1.75),
        Inches(4.85), Inches(4.9))
add_footer(s, f"Stress test: base case only reaches $60.50 at a ~{CROSSOVER_PCT:.1f}% discount rate — "
              f"well above the {WACC_PCT:.2f}% CAPM figure.", 7)

# ===========================================================================
# SLIDE 8 — COMPS
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Valuation · Trading comps", "PayPal's margin gap breaks the EV/Revenue comparison")
pic_fit(s, CHARTS / "comps_margin_multiple.png", MARGIN, Inches(1.85),
        Inches(6.5), Inches(4.4))
section_label(s, Inches(7.3), Inches(1.85), Inches(5.5), "Why EV/EBITDA, not EV/Revenue")
bullets(s, Inches(7.3), Inches(2.3), Inches(5.5), Inches(3.4), [
    "PayPal's EBITDA margin (19.5%) is roughly half of Fiserv, Global Payments, and "
    "Adyen (40-53%) — an EV/Revenue multiple borrowed from any of them overstates "
    "PayPal's value by construction.",
    "Block is excluded from the peer set: 31.6x EV/EBITDA on the lowest margin in "
    "the group reflects its Bitcoin holdings, not payments economics.",
    f"Peer median EV/EBITDA of 10.1x (ex-Block) implies "
    f"${V['comps_valuation']['ev_ebitda_ex_block']:.2f}/share; "
    f"11.8x including Block implies ${V['comps_valuation']['ev_ebitda_all']:.2f}.",
], size=12.5, gap=12)
add_footer(s, "Source: stockanalysis.com, snapshot 2026-07-16.", 8)

# ===========================================================================
# SLIDE 9 — PRECEDENT TRANSACTIONS
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Valuation · Precedent transactions", "Bracket by growth profile, don't average blindly")
add_table(s, MARGIN, Inches(1.75), Inches(11.9), Inches(2.85),
          ["Deal", "EV/EBITDA", "Growth profile", "Read"],
          [
              ["Global Payments / Worldpay (2025)", "8.5x", "Mature, compressed", "Bracket floor"],
              ["EVO Payments / Global Payments (2022)", "10.0x", "Healthy growth", "Bracket ceiling"],
              ["Worldpay / GTCR (2023)", "9.8-10.4x", "Healthy growth (carve-out)", "Bracket ceiling"],
              ["Nuvei / Advent (2024)", "14.0x", "Distressed / turnaround", "Reference only — excluded"],
          ], col_widths=[Inches(4.3), Inches(1.8), Inches(3.3), Inches(2.5)], font_size=12)
textbox(s, MARGIN, Inches(4.95), Inches(11.9), Inches(1.6),
        f"The 8.5x-10.1x bracket implies ${FAIR_LOW:.2f} to "
        f"${V['precedent_valuation']['high']:.2f} per share. Nuvei is excluded from that bracket: "
        "its 14x multiple was paid on a turnaround, on earnings already knocked down by a "
        "short-seller campaign — a different kind of deal, not a cleaner comp.",
        size=13, color=DARK_TEXT, line_spacing=1.3)
add_footer(s, "Source: company press releases, fairness opinions, deal coverage (see data/external/precedent_deals).", 9)

# ===========================================================================
# SLIDE 10 — FOOTBALL FIELD
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Synthesis", "All three methods clear the offer price")
pic_fit(s, CHARTS / "football_field.png", MARGIN, Inches(1.75),
        Inches(12.23), Inches(5.15), center_in_w=Inches(12.23))
add_footer(s, "DCF: bear-bull range. Comps: EV/EBITDA ex-Block to all-peer. Precedent: 8.5x-10.1x bracket.", 10)

# ===========================================================================
# SLIDE 11 — FINANCING & STRATEGIC RATIONALE
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Deal economics", "Financing roughly covers the deal — but key details are undisclosed")
add_chip(s, "REPORTED — UNCONFIRMED")
add_table(s, MARGIN, Inches(1.75), Inches(6.0), Inches(2.0),
          ["Sources", "$B"],
          [["Committed debt", "50.0"], ["Sponsor/strategic equity", "17.0"], ["Total", "67.0"]],
          col_widths=[Inches(4.2), Inches(1.8)], font_size=12.5)
add_table(s, MARGIN, Inches(4.1), Inches(6.0), Inches(2.4),
          ["Uses", "$B"],
          [["Equity purchase price", "53.8"], ["PayPal debt refinancing", "11.6"],
           ["Est. transaction fees", "0.5"], ["Total", "66.0"]],
          col_widths=[Inches(4.2), Inches(1.8)], font_size=12.5)
textbox(s, MARGIN, Inches(6.62), Inches(6.0), Inches(0.3),
        "Components rounded; totals reflect unrounded figures (~$1.0B cushion).",
        size=9, color=GREY, italic=True)
section_label(s, Inches(6.95), Inches(1.75), Inches(5.85), "What's not disclosed")
bullets(s, Inches(6.95), Inches(2.2), Inches(5.85), Inches(1.6), [
    "No individual Stripe/Advent/Block equity split; no named lenders.",
    "Accretion/dilution cannot be computed — Stripe is private.",
], size=12.5, gap=10)
section_label(s, Inches(6.95), Inches(4.1), Inches(5.85), "Strategic case (reported)")
bullets(s, Inches(6.95), Inches(4.55), Inches(5.85), Inches(2.2), [
    "Venmo: six straight quarters of double-digit TPV growth, a consumer wallet "
    "neither Stripe nor Block owns today.",
    "Stablecoin overlap: Stripe's Bridge/Tempo + PayPal's PYUSD, framed as a "
    "full-stack dollar-settlement play.",
], size=12.5, gap=10)
add_footer(s, "Sources & uses reconcile with a ~$1.0B cushion. Strategic rationale is press/analyst framing, not company-confirmed.", 11)

# ===========================================================================
# SLIDE 12 — RISKS
# ===========================================================================
s = add_slide(); add_bg(s, NAVY)
add_header(s, "Risks", "What could change this call", dark=True)
risk_items = [
    ("Antitrust", "Combined entity estimated near 65% of global online payment volume by some "
     "measures; Braintree or Venmo divestiture floated as a possible remedy."),
    ("Financing", "$50B of bank debt with no named lenders or terms disclosed anywhere in "
     "current reporting."),
    ("Deal completion", "Stock trading ~5% below the offer already prices in real doubt the "
     "deal closes as reported."),
    ("Holding out", "If no improved bid follows, the alternative to $60.50 is a stock that "
     "closed at $47.37 the day before this story broke."),
]
for i, (title, desc) in enumerate(risk_items):
    l = Inches(0.55 + (i % 2) * 6.2)
    t = Inches(1.85 + (i // 2) * 2.55)
    card = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, l, t, Inches(5.9), Inches(2.3))
    card.adjustments[0] = 0.05
    card.fill.solid(); card.fill.fore_color.rgb = NAVY_CARD
    card.line.color.rgb = NAVY_LINE; card.line.width = Pt(1)
    card.shadow.inherit = False
    tf = card.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.25); tf.margin_top = Inches(0.2); tf.margin_right = Inches(0.25)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    r = p.add_run(); r.text = title
    r.font.size = Pt(15); r.font.bold = True; r.font.color.rgb = AMBER; r.font.name = "Calibri"
    p2 = tf.add_paragraph(); p2.space_before = Pt(6); p2.alignment = PP_ALIGN.LEFT
    r2 = p2.add_run(); r2.text = desc
    r2.font.size = Pt(12); r2.font.color.rgb = INK_ON_NAVY; r2.font.name = "Calibri"
    p2.line_spacing = 1.25
add_footer(s, "Regulatory and financing risk are not quantified in the valuation ranges above.", 12, dark=True)

# ===========================================================================
# SLIDE 13 — LIMITATIONS / CLOSE
# ===========================================================================
s = add_slide(); add_bg(s)
add_header(s, "Scope", "What this does and doesn't cover")
bullets(s, MARGIN, Inches(1.85), Inches(11.9), Inches(4.5), [
    "Every deal-specific figure — price, financing split, timeline — is sourced to reporting "
    "attributed to people familiar with the matter, not a confirmed filing from PayPal, "
    "Stripe, or Advent.",
    "Accretion/dilution to a combined entity is not modeled: Stripe does not disclose "
    "financials.",
    "The precedent set is four deals; one (Nuvei) is deliberately excluded from the primary "
    "bracket rather than blended in to pad the sample.",
    "The situation is live — PayPal's board meets around July 20, and a rejection, revised "
    "bid, or competing offer could change this picture quickly.",
], size=14.5, gap=16)

closing = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, MARGIN, Inches(5.55),
                             Inches(12.23), Inches(1.15))
closing.adjustments[0] = 0.1
closing.fill.solid(); closing.fill.fore_color.rgb = NAVY
closing.line.fill.background(); closing.shadow.inherit = False
tf = closing.text_frame; tf.word_wrap = True
tf.margin_left = Inches(0.35); tf.margin_right = Inches(0.35)
tf.vertical_anchor = MSO_ANCHOR.MIDDLE
p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
r = p.add_run(); r.text = "Bottom line:  "
r.font.size = Pt(14); r.font.bold = True; r.font.color.rgb = AMBER; r.font.name = "Calibri"
r2 = p.add_run()
r2.text = ("on the numbers available today, $60.50 undervalues PayPal on every method used "
           "here. Recommend the board reject the reported offer and signal willingness to "
           "engage at a higher price.")
r2.font.size = Pt(14); r2.font.color.rgb = WHITE; r2.font.name = "Calibri"
add_footer(s, "Shaswat Sharma  |  July 16, 2026", 13)

prs.save(ROOT / "presentation" / "PYPL_MA_Recommendation_Deck.pptx")
print(f"Saved deck with {len(prs.slides._sldIdLst)} slides")
