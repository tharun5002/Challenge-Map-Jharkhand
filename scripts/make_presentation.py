"""Build the ChallengeMap presentation (ChallengeMap-Overview.pptx).

Run from the project root:

    python scripts/make_presentation.py

Uses the project's sand / ink / teal palette and native PowerPoint shapes so the
deck stays editable. Every figure comes from docs/RESULTS.md, docs/DATA.md and
docs/ARCHITECTURE.md; no number is illustrative.
"""

from __future__ import annotations

from pathlib import Path

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Inches, Pt

# --------------------------------------------------------------------------
# Brand
# --------------------------------------------------------------------------
INK = RGBColor(0x0B, 0x1F, 0x2A)
INK_900 = RGBColor(0x07, 0x16, 0x20)
INK_700 = RGBColor(0x12, 0x32, 0x41)
INK_600 = RGBColor(0x1B, 0x45, 0x57)
SAND = RGBColor(0xF7, 0xF4, 0xEF)
SAND_50 = RGBColor(0xFC, 0xFA, 0xF7)
SAND_200 = RGBColor(0xED, 0xE7, 0xDC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEAL = RGBColor(0x0F, 0x76, 0x6E)
TEAL_BRIGHT = RGBColor(0x14, 0xB8, 0xA6)
TEAL_SOFT = RGBColor(0xCC, 0xFB, 0xF1)
AMBER = RGBColor(0xD9, 0x77, 0x06)
AMBER_SOFT = RGBColor(0xFE, 0xF3, 0xC7)
CRIMSON = RGBColor(0xB9, 0x1C, 0x1C)
MUTED = RGBColor(0x4A, 0x6B, 0x7A)
LINE = RGBColor(0xE2, 0xDC, 0xD2)
LINE_STRONG = RGBColor(0xCB, 0xC1, 0xB3)
WHITE_70 = RGBColor(0xB8, 0xC7, 0xCD)

FONT = "Segoe UI"
FONT_LIGHT = "Segoe UI Light"

SW, SH = Inches(13.333), Inches(7.5)
MARGIN = Inches(0.75)
CONTENT_W = SW - 2 * MARGIN

prs = Presentation()
prs.slide_width = SW
prs.slide_height = SH
BLANK = prs.slide_layouts[6]


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def add_slide(bg=SAND):
    slide = prs.slides.add_slide(BLANK)
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = bg
    return slide


def rect(slide, x, y, w, h, fill=None, line=None, radius=None, line_w=1.0):
    kind = MSO_SHAPE.ROUNDED_RECTANGLE if radius is not None else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(kind, x, y, w, h)
    if radius is not None:
        shape.adjustments[0] = radius
    shape.shadow.inherit = False
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(line_w)
    shape.text_frame.word_wrap = True
    return shape


def oval(slide, x, y, w, h, fill, alpha=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.OVAL, x, y, w, h)
    shape.shadow.inherit = False
    shape.line.fill.background()
    shape.fill.solid()
    if alpha is not None:
        # Blend toward the ink background instead of using drawing alpha, which
        # some renderers flatten anyway.
        t = alpha / 100.0
        fill = RGBColor(
            int(INK[0] + (fill[0] - INK[0]) * t),
            int(INK[1] + (fill[1] - INK[1]) * t),
            int(INK[2] + (fill[2] - INK[2]) * t),
        )
    shape.fill.fore_color.rgb = fill
    return shape


def text(
    slide,
    value,
    x,
    y,
    w,
    h,
    size=14,
    color=INK,
    bold=False,
    italic=False,
    align=PP_ALIGN.LEFT,
    anchor=MSO_ANCHOR.TOP,
    font=FONT,
    line_spacing=1.0,
    space_after=0,
    caps=False,
):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = 0
    tf.margin_right = 0
    tf.margin_top = 0
    tf.margin_bottom = 0
    tf.vertical_anchor = anchor
    lines = value.split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        p.space_after = Pt(space_after)
        run = p.add_run()
        run.text = line.upper() if caps else line
        f = run.font
        f.name = font
        f.size = Pt(size)
        f.bold = bold
        f.italic = italic
        f.color.rgb = color
    return box


def rich(slide, runs, x, y, w, h, align=PP_ALIGN.LEFT, line_spacing=1.0):
    """A paragraph made of (text, size, color, bold) runs."""
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    for value, size, color, bold in runs:
        r = p.add_run()
        r.text = value
        r.font.name = FONT
        r.font.size = Pt(size)
        r.font.bold = bold
        r.font.color.rgb = color
    return box


def bullets(slide, items, x, y, w, h, size=14, color=INK_600, gap=9, bullet_color=TEAL):
    box = slide.shapes.add_textbox(x, y, w, h)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(gap)
        p.line_spacing = 1.12
        lead = p.add_run()
        lead.text = "—  "
        lead.font.name = FONT
        lead.font.size = Pt(size)
        lead.font.bold = True
        lead.font.color.rgb = bullet_color
        if isinstance(item, tuple):
            head, rest = item
            r1 = p.add_run()
            r1.text = head
            r1.font.name = FONT
            r1.font.size = Pt(size)
            r1.font.bold = True
            r1.font.color.rgb = INK
            r2 = p.add_run()
            r2.text = rest
            r2.font.name = FONT
            r2.font.size = Pt(size)
            r2.font.color.rgb = color
        else:
            r = p.add_run()
            r.text = item
            r.font.name = FONT
            r.font.size = Pt(size)
            r.font.color.rgb = color
    return box


def header(slide, number, kicker, title, dark=False, subtitle=None):
    kicker_color = TEAL_BRIGHT if dark else TEAL
    title_color = WHITE if dark else INK
    text(slide, kicker, MARGIN, Inches(0.52), Inches(9), Inches(0.25),
         size=10.5, color=kicker_color, bold=True, caps=True)
    text(slide, title, MARGIN, Inches(0.82), Inches(11.9), Inches(0.62),
         size=28, color=title_color, bold=True)
    if subtitle:
        text(slide, subtitle, MARGIN, Inches(1.44), Inches(11.6), Inches(0.4),
             size=12.5, color=WHITE_70 if dark else MUTED)
    footer(slide, number, dark)


def footer(slide, number, dark=False):
    color = RGBColor(0x6F, 0x86, 0x90) if dark else RGBColor(0x8A, 0x9B, 0xA3)
    line_color = RGBColor(0x1E, 0x3B, 0x49) if dark else LINE
    ln = slide.shapes.add_connector(1, MARGIN, Inches(6.92), SW - MARGIN, Inches(6.92))
    ln.line.color.rgb = line_color
    ln.line.width = Pt(0.75)
    text(slide, "ChallengeMap  ·  Jharkhand civic challenge discovery", MARGIN,
         Inches(7.02), Inches(8), Inches(0.25), size=9, color=color)
    text(slide, f"{number:02d}", SW - MARGIN - Inches(1.2), Inches(7.02), Inches(1.2),
         Inches(0.25), size=9, color=color, bold=True, align=PP_ALIGN.RIGHT)


def chip(slide, label, x, y, w=None, fill=WHITE, color=INK_600, line=LINE, size=10):
    if w is None:
        w = Inches(0.16 * len(label) + 0.34)
    shape = rect(slide, x, y, w, Inches(0.32), fill=fill, line=line, radius=0.5)
    tf = shape.text_frame
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name = FONT
    r.font.size = Pt(size)
    r.font.bold = True
    r.font.color.rgb = color
    return shape


def card(slide, x, y, w, h, fill=WHITE, line=LINE, radius=0.05):
    return rect(slide, x, y, w, h, fill=fill, line=line, radius=radius)


def arrow(slide, x, y, w, color=LINE_STRONG):
    shape = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, x, y, w, Inches(0.16))
    shape.shadow.inherit = False
    shape.line.fill.background()
    shape.fill.solid()
    shape.fill.fore_color.rgb = color


def metric(slide, value, label, x, y, w, value_size=32, color=INK, note=None):
    text(slide, value, x, y, w, Inches(0.55), size=value_size, color=color, bold=True)
    text(slide, label, x, y + Inches(0.52), w, Inches(0.28), size=10, color=MUTED)
    if note:
        text(slide, note, x, y + Inches(0.78), w, Inches(0.28), size=9, color=TEAL,
             bold=True)


# --------------------------------------------------------------------------
# 01 — Cover
# --------------------------------------------------------------------------
s = add_slide(INK)
# faint grid
for gx in range(0, 14):
    ln = s.shapes.add_connector(1, Inches(gx * 1.0), 0, Inches(gx * 1.0), SH)
    ln.line.color.rgb = RGBColor(0x14, 0x2E, 0x3B)
    ln.line.width = Pt(0.5)
for gy in range(0, 8):
    ln = s.shapes.add_connector(1, 0, Inches(gy * 1.0), SW, Inches(gy * 1.0))
    ln.line.color.rgb = RGBColor(0x14, 0x2E, 0x3B)
    ln.line.width = Pt(0.5)

oval(s, Inches(8.6), Inches(-2.0), Inches(7.4), Inches(7.4), TEAL, alpha=16)
oval(s, Inches(10.0), Inches(3.6), Inches(4.8), Inches(4.8), TEAL_BRIGHT, alpha=8)

text(s, "Jharkhand  ·  societal challenge discovery", MARGIN, Inches(1.05),
     Inches(8), Inches(0.3), size=11, color=TEAL_BRIGHT, bold=True, caps=True)
text(s, "Every complaint\nis a signal.", MARGIN, Inches(1.5), Inches(8.4), Inches(2.1),
     size=54, color=WHITE, bold=True, line_spacing=1.0)
text(s, "ChallengeMap turns scattered citizen reports into ranked,\nverifiable challenge briefs that universities, NGOs and\nindustry can act on.",
     MARGIN, Inches(3.78), Inches(8.2), Inches(1.5), size=16, color=WHITE_70,
     line_spacing=1.35)

# small brief card
card_x, card_y = Inches(9.28), Inches(1.6)
card(prs.slides[-1], card_x, card_y, Inches(3.1), Inches(2.6),
     fill=RGBColor(0x10, 0x2B, 0x38), line=RGBColor(0x24, 0x46, 0x54), radius=0.04)
text(s, "CHALLENGE BRIEF  ·  #WM-02", card_x + Inches(0.28), card_y + Inches(0.26),
     Inches(2.6), Inches(0.25), size=8, color=TEAL_BRIGHT, bold=True)
text(s, "Contaminated water\nacross 6 blocks", card_x + Inches(0.28),
     card_y + Inches(0.62), Inches(2.55), Inches(0.7), size=15, color=WHITE, bold=True,
     line_spacing=1.15)
text(s, "PRIORITY  87 / 100", card_x + Inches(0.28), card_y + Inches(1.55),
     Inches(2.4), Inches(0.3), size=11, color=AMBER, bold=True)
text(s, "24 reports  ·  5 districts  ·  3 matches", card_x + Inches(0.28),
     card_y + Inches(1.95), Inches(2.5), Inches(0.35), size=9, color=WHITE_70)

meta_y = Inches(5.85)
ln = s.shapes.add_connector(1, MARGIN, meta_y - Inches(0.25), SW - MARGIN,
                            meta_y - Inches(0.25))
ln.line.color.rgb = RGBColor(0x24, 0x46, 0x54)
ln.line.width = Pt(0.75)
for i, (k, v) in enumerate([
    ("Stack", "FastAPI  ·  Next.js 15  ·  SQLite"),
    ("Pipeline", "TF-IDF  ·  clustering  ·  explainable ranking"),
    ("Status", "Prototype  ·  measured on synthetic corpus"),
]):
    x = MARGIN + Inches(4.0) * i
    text(s, k.upper(), x, meta_y, Inches(3.4), Inches(0.22), size=8.5, color=TEAL_BRIGHT,
         bold=True)
    text(s, v, x, meta_y + Inches(0.26), Inches(3.6), Inches(0.3), size=10.5,
         color=WHITE_70)
text(s, "December 2026", SW - MARGIN - Inches(2.2), Inches(0.62), Inches(2.2),
     Inches(0.3), size=10.5, color=WHITE_70, align=PP_ALIGN.RIGHT)


# --------------------------------------------------------------------------
# 02 — The problem
# --------------------------------------------------------------------------
s = add_slide()
header(s, 2, "The problem", "Complaints arrive singly. Problems arrive in patterns.")

text(s, "A citizen report is a data point. A hundred similar reports across five districts is a\n"
        "challenge worth funding — but no one can see that shape today.",
     MARGIN, Inches(1.42), Inches(7.0), Inches(0.8), size=13.5, color=MUTED,
     line_spacing=1.3)

bullets(s, [
    ("Fragmented.  ", "Portals publish one lodgement at a time, small threads or aggregate counts — rarely raw text."),
    ("Multilingual.  ", "Hindi, English and Hinglish mix within the same issue, so keyword search misses half of it."),
    ("Duplicated.  ", "The same outage is filed again and again; in the development corpus 10% of rows are injected duplicates."),
    ("Undirected.  ", "Even when text is available, nothing tells a university or NGO which problem to take up first."),
], MARGIN, Inches(2.45), Inches(7.1), Inches(3.4), size=13, gap=12)

# right panel
px, py = Inches(8.3), Inches(1.5)
card(s, px, py, Inches(4.28), Inches(4.9), fill=WHITE)
text(s, "WHAT THE CURRENT TOOLING GIVES YOU", px + Inches(0.32), py + Inches(0.3),
     Inches(3.7), Inches(0.25), size=8.5, color=TEAL, bold=True)
for i, (n, label) in enumerate([
    ("1", "Single complaints,\nnot issue clusters"),
    ("2", "Counts,\nnot evidence quotes"),
    ("3", "No severity or\nrecurrence ranking"),
    ("4", "No route to an\norganisation that can act"),
]):
    yy = py + Inches(0.75) + Inches(0.98) * i
    circle = oval(s, px + Inches(0.32), yy, Inches(0.38), Inches(0.38),
                  TEAL_SOFT)
    tf = circle.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = n
    r.font.name = FONT
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = TEAL
    text(s, label, px + Inches(0.86), yy - Inches(0.02), Inches(3.1), Inches(0.7),
         size=12, color=INK_600, line_spacing=1.15)

text(s, "No number in this deck describes real Jharkhand complaint data.", MARGIN,
     Inches(6.52), Inches(8), Inches(0.3), size=9, color=RGBColor(0x8A, 0x9B, 0xA3),
     italic=True)


# --------------------------------------------------------------------------
# 03 — The idea
# --------------------------------------------------------------------------
s = add_slide()
header(s, 3, "The idea", "One pipeline: complaint → cluster → ranked brief → partner")

text(s, "ChallengeMap is a working full-stack prototype that turns many small reports into one\n"
        "decision-ready artefact, with the evidence still attached.",
     MARGIN, Inches(1.4), Inches(11.5), Inches(0.7), size=13.5, color=MUTED,
     line_spacing=1.3)

items = [
    ("Capture", "Citizens submit in Hindi, English or Hinglish. Duplicates surface before the report is filed."),
    ("Cluster", "Related reports become draft challenges; c-TF-IDF gives each a readable name."),
    ("Rank", "A five-component priority index orders the queue and shows its own arithmetic."),
    ("Match", "Capability- and district-aware scores propose the partners who can act."),
]
cw = Inches(2.85)
gap = Inches(0.2)
for i, (head, body) in enumerate(items):
    x = MARGIN + i * (cw + gap)
    card(s, x, Inches(2.35), cw, Inches(2.55))
    rect(s, x, Inches(2.35), cw, Inches(0.07), fill=TEAL if i % 2 == 0 else TEAL_BRIGHT)
    text(s, f"0{i + 1}", x + Inches(0.24), Inches(2.6), Inches(1), Inches(0.45),
         size=24, color=TEAL_SOFT if False else TEAL, bold=True)
    text(s, head, x + Inches(0.24), Inches(3.12), cw - Inches(0.48), Inches(0.35),
         size=15, color=INK, bold=True)
    text(s, body, x + Inches(0.24), Inches(3.52), cw - Inches(0.45), Inches(1.2),
         size=11, color=MUTED, line_spacing=1.2)

band = card(s, MARGIN, Inches(5.25), CONTENT_W, Inches(1.12), fill=INK, line=None)
text(s, "HUMAN AUTHORITY IS A DESIGN CONSTRAINT, NOT A FALLBACK", MARGIN + Inches(0.36),
     Inches(5.47), Inches(9), Inches(0.25), size=8.5, color=TEAL_BRIGHT, bold=True)
text(s, "No duplicate is merged automatically and no brief is published automatically. The machine ranks;\n"
        "a citizen or an administrator decides.",
     MARGIN + Inches(0.36), Inches(5.75), Inches(11.6), Inches(0.55), size=12.5,
     color=WHITE, line_spacing=1.25)


# --------------------------------------------------------------------------
# 04 — Pipeline / lifecycle
# --------------------------------------------------------------------------
s = add_slide()
header(s, 4, "How it works", "The life of a complaint, end to end")

steps = [
    ("01", "Submit", "POST /complaints\nstores the report with\ndistrict and provenance."),
    ("02", "Intercept", "Top-5 same-district\nTF-IDF neighbours\nshown as candidates."),
    ("03", "Attach", "Citizen merges, or\nkeeps the report\nseparate. Never forced."),
    ("04", "Cluster", "Admin job groups the\nqueue, names clusters,\nwrites draft briefs."),
    ("05", "Rank", "Priority index scores\nseverity, reach, volume,\nspread, recurrence."),
    ("06", "Match & publish", "Partners proposed,\nadmin confirms, brief\nbecomes public."),
]
n = len(steps)
bw = Inches(1.72)
bgap = (CONTENT_W - bw * n) / (n - 1)
for i, (num, head, body) in enumerate(steps):
    x = MARGIN + i * (bw + bgap)
    card(s, x, Inches(2.0), bw, Inches(2.85))
    text(s, num, x + Inches(0.18), Inches(2.15), bw - Inches(0.3), Inches(0.4),
         size=11, color=TEAL, bold=True)
    text(s, head, x + Inches(0.18), Inches(2.52), bw - Inches(0.28), Inches(0.4),
         size=13.5, color=INK, bold=True)
    text(s, body, x + Inches(0.18), Inches(3.0), bw - Inches(0.28), Inches(1.6),
         size=9.8, color=MUTED, line_spacing=1.25)
    if i < n - 1:
        arrow(s, x + bw + Inches(0.02), Inches(3.35), bgap - Inches(0.06))

# bottom: what the admin sees
card(s, MARGIN, Inches(5.15), CONTENT_W, Inches(1.25), fill=WHITE)
text(s, "ADMIN REVIEW CONSOLE", MARGIN + Inches(0.3), Inches(5.34), Inches(4), Inches(0.25),
     size=8.5, color=TEAL, bold=True)
text(s, "Stats  ·  pending queue  ·  re-cluster  ·  rename  ·  publish  ·  confirm or decline matches  ·  partner accounts",
     MARGIN + Inches(0.3), Inches(5.64), Inches(12), Inches(0.5), size=12,
     color=INK_600, line_spacing=1.2)
text(s, "The re-cluster job is synchronous and deletes only previous drafts — published briefs are never touched.",
     MARGIN + Inches(0.3), Inches(6.02), Inches(11), Inches(0.3), size=9.5, color=MUTED,
     italic=True)


# --------------------------------------------------------------------------
# 05 — Product tour
# --------------------------------------------------------------------------
s = add_slide()
header(s, 5, "Product", "A working interface for all four audiences")

routes = [
    ("Landing  /", "24-district intensity grid, live counters and featured briefs."),
    ("Challenge library  /challenges", "Published clusters with a visible fallback badge when the API is offline."),
    ("Brief  /challenges/[slug]", "Evidence quotes, monthly trend, districts and explainable priority."),
    ("Submit  /submit", "Report form with live duplicate interception and merge or keep-separate choice."),
    ("Partner portal  /partners/dashboard", "Matched challenges, capability fit and interest decisions."),
    ("Admin  /admin", "Queue, stats, re-clustering, publishing, renaming and match decisions."),
]
cw, ch = Inches(5.86), Inches(1.28)
for i, (head, body) in enumerate(routes):
    col, row = i % 2, i // 2
    x = MARGIN + col * (cw + Inches(0.18))
    y = Inches(1.75) + row * (ch + Inches(0.16))
    card(s, x, y, cw, ch)
    rect(s, x, y, Inches(0.06), ch, fill=TEAL if i % 3 == 0 else TEAL_BRIGHT)
    text(s, head, x + Inches(0.3), y + Inches(0.2), cw - Inches(0.5), Inches(0.32),
         size=13, color=INK, bold=True)
    text(s, body, x + Inches(0.3), y + Inches(0.58), cw - Inches(0.55), Inches(0.55),
         size=10.5, color=MUTED, line_spacing=1.2)

text(s, "Responsive, keyboard navigable, and sets Hindi in Noto Sans Devanagari. Public reads fail soft;\n"
        "mutations surface the API error instead of hiding it.",
     MARGIN, Inches(6.05), Inches(11.8), Inches(0.6), size=10.5, color=MUTED,
     line_spacing=1.25)


# --------------------------------------------------------------------------
# 06 — Architecture
# --------------------------------------------------------------------------
s = add_slide()
header(s, 6, "Architecture", "Three tiers, no container or queue required")

# stack diagram (left)
dx, dy, dw = MARGIN, Inches(1.62), Inches(7.55)
layers = [
    ("Presentation", "React 19  ·  Next.js 15 App Router  ·  TypeScript  ·  Tailwind",
     "Public pages fail soft to seeded demo data; authenticated pages call the API.", WHITE, INK),
    ("Application", "FastAPI  ·  /api/v1  ·  OpenAPI at /docs",
     "Routers → services → store. JWT auth, RBAC and an audit log.", TEAL_SOFT, TEAL),
    ("Persistence", "SQLite  ·  challenge_map.db  ·  nine tables",
     "All SQL confined to api/store.py — the single seam for a Postgres migration.", WHITE, INK),
]
for i, (name, tech, note, fill, name_color) in enumerate(layers):
    y = dy + i * Inches(1.5)
    card(s, dx, y, dw, Inches(1.22), fill=fill, line=LINE if i != 1 else TEAL)
    text(s, name.upper(), dx + Inches(0.3), y + Inches(0.18), Inches(1.6), Inches(0.25),
         size=8.5, color=name_color, bold=True)
    text(s, tech, dx + Inches(1.95), y + Inches(0.16), dw - Inches(2.2), Inches(0.32),
         size=12, color=INK, bold=True)
    text(s, note, dx + Inches(1.95), y + Inches(0.55), dw - Inches(2.2), Inches(0.55),
         size=9.5, color=MUTED, line_spacing=1.2)
    if i < 2:
        text(s, "▼", dx + Inches(0.42), y + Inches(1.22), Inches(0.4), Inches(0.28),
             size=10, color=LINE_STRONG, align=PP_ALIGN.CENTER)

# side chips
sx = Inches(8.72)
text(s, "STACK IN ONE LOOK", sx, Inches(1.66), Inches(4), Inches(0.25), size=8.5,
     color=TEAL, bold=True)
for i, label in enumerate([
    "Next.js 15  ·  React 19",
    "FastAPI  ·  uvicorn",
    "Argon2id  ·  JWT refresh rotation",
    "scikit-learn  ·  pandas  ·  numpy",
    "SQLite  ·  online backup API",
    "127 tests  ·  GitHub Actions CI",
]):
    chip(s, label, sx, Inches(2.02) + i * Inches(0.46), w=Inches(3.85),
         size=10, fill=WHITE if i % 2 == 0 else SAND_50)
text(s, "Measured deviation from the target stack", sx, Inches(5.0), Inches(3.9),
     Inches(0.3), size=8.5, color=TEAL, bold=True)
text(s, "Postgres + pgvector is Phase 2. SBERT is implemented but not installed, so every "
        "reported number comes from TF-IDF baselines.",
     sx, Inches(5.3), Inches(3.85), Inches(1.2), size=10, color=MUTED, line_spacing=1.3)


# --------------------------------------------------------------------------
# 07 — Roles & trust
# --------------------------------------------------------------------------
s = add_slide()
header(s, 7, "Access & trust", "Three roles, enforced server-side")

roles = [
    ("Citizen", "Report, track, decide", [
        "Submit a complaint",
        "See duplicate candidates",
        "Merge or keep separate",
        "Track clustering status",
        "Read own reports and give feedback",
    ], TEAL),
    ("Partner", "Find and claim fit", [
        "See own organisation's matches",
        "Inspect the score breakdown",
        "Filter by capability fit",
        "Express interest on published briefs",
    ], AMBER),
    ("Administrator", "Steward the queue", [
        "Stats and pending reports",
        "Re-cluster, rename, publish",
        "Confirm or decline matches",
        "Create staff and partner accounts",
        "Inspect model metrics and audit log",
    ], INK_600),
]
cw = Inches(3.84)
for i, (name, tag, caps, accent) in enumerate(roles):
    x = MARGIN + i * (cw + Inches(0.24))
    card(s, x, Inches(1.62), cw, Inches(3.65))
    rect(s, x, Inches(1.62), cw, Inches(0.07), fill=accent)
    text(s, name, x + Inches(0.3), Inches(1.9), cw - Inches(0.5), Inches(0.4),
         size=17, color=INK, bold=True)
    text(s, tag, x + Inches(0.3), Inches(2.34), cw - Inches(0.5), Inches(0.3),
         size=10, color=accent, bold=True, caps=True)
    bullets(s, caps, x + Inches(0.3), Inches(2.78), cw - Inches(0.55), Inches(2.3),
            size=11.6, gap=11, bullet_color=accent)

card(s, MARGIN, Inches(5.5), CONTENT_W, Inches(0.95), fill=SAND_200, line=None)
text(s, "Every authorisation decision happens in api/deps.py — the UI's role-bound navigation is cosmetic. "
        "Passwords use Argon2id with a transparent PBKDF2 upgrade; refresh tokens are stored as SHA-256 digests "
        "and rotated on use.",
     MARGIN + Inches(0.3), Inches(5.68), Inches(11.9), Inches(0.6), size=10.5,
     color=INK_600, line_spacing=1.25)


# --------------------------------------------------------------------------
# 08 — Data
# --------------------------------------------------------------------------
s = add_slide()
header(s, 8, "The data", "A reproducible corpus, built to be measured")

stats = [
    ("15,000", "training complaints", "seed 42"),
    ("2,000", "held-out, separate seed", "never tuned on"),
    ("24", "Jharkhand districts", "all of them"),
    ("12", "issue domains", "71 sub-issues"),
    ("3", "language registers", "Hindi · English · Hinglish"),
    ("1,500", "injected duplicates", "1,200 near · 300 exact"),
]
cw = Inches(3.84)
for i, (v, label, note) in enumerate(stats):
    col, row = i % 3, i // 3
    x = MARGIN + col * (cw + Inches(0.24))
    y = Inches(1.6) + row * Inches(1.62)
    card(s, x, y, cw, Inches(1.42))
    metric(s, v, label, x + Inches(0.3), y + Inches(0.2), cw - Inches(0.5), 28)
    text(s, note, x + Inches(0.3), y + Inches(1.03), cw - Inches(0.5), Inches(0.25),
         size=9, color=TEAL, bold=True)

# honest disclosure band
card(s, MARGIN, Inches(5.0), CONTENT_W, Inches(1.5), fill=INK, line=None)
text(s, "THE HONEST PART", MARGIN + Inches(0.34), Inches(5.2), Inches(5), Inches(0.25),
     size=8.5, color=TEAL_BRIGHT, bold=True)
text(s, "No openly downloadable bulk corpus of Jharkhand complaints exists, so every row is synthetic and\n"
        "every metric is synthetic-only. A synthetic row is structurally forbidden from being marked verified.",
     MARGIN + Inches(0.34), Inches(5.5), Inches(11.8), Inches(0.85), size=12, color=WHITE,
     line_spacing=1.3)


# --------------------------------------------------------------------------
# 09 — Duplicate detection results
# --------------------------------------------------------------------------
s = add_slide()
header(s, 9, "Measured · deduplication", "Duplicate detection peaks at F1 0.743")

# chart
cx, cy = Inches(0.9), Inches(2.3)
cw_, ch_ = Inches(7.4), Inches(3.3)
base_y = cy + ch_
# axis
ln = s.shapes.add_connector(1, cx, base_y, cx + cw_, base_y)
ln.line.color.rgb = LINE_STRONG
ln.line.width = Pt(1)

sweep = [
    (0.30, 0.066), (0.35, 0.073), (0.40, 0.086), (0.45, 0.110), (0.50, 0.156),
    (0.55, 0.226), (0.60, 0.322), (0.65, 0.438), (0.70, 0.544), (0.75, 0.645),
    (0.80, 0.738), (0.85, 0.743), (0.90, 0.665), (0.95, 0.400), (1.00, 0.352),
]
n = len(sweep)
slot = cw_ / n
bar_w = slot * 0.62
for i, (thr, f1) in enumerate(sweep):
    h = Emu(int(ch_ * (f1 / 0.85)))
    x = cx + slot * i + (slot - bar_w) / 2
    color = TEAL if thr != 0.85 else TEAL_BRIGHT
    shape = rect(s, x, base_y - h, bar_w, h, fill=color, radius=0.12)
    shape.line.fill.background()
    if i % 2 == 0:
        text(s, f"{thr:.2f}", cx + slot * i - Inches(0.06), base_y + Inches(0.08),
             slot, Inches(0.24), size=8, color=MUTED, align=PP_ALIGN.CENTER)
    if thr == 0.85:
        text(s, "0.743", x - Inches(0.28), base_y - h - Inches(0.3), Inches(0.85),
             Inches(0.25), size=10, color=TEAL, bold=True, align=PP_ALIGN.CENTER)
text(s, "Cosine threshold  →", cx + cw_ - Inches(1.9), base_y + Inches(0.42),
     Inches(1.9), Inches(0.25), size=8.5, color=MUTED, align=PP_ALIGN.RIGHT)
text(s, "F1", cx - Inches(0.45), cy - Inches(0.05), Inches(0.4), Inches(0.25), size=8.5,
     color=MUTED, bold=True)

# right stats
rx = Inches(8.75)
text(s, "BEST OPERATING POINT", rx, Inches(1.7), Inches(4), Inches(0.25), size=8.5,
     color=TEAL, bold=True)
text(s, "0.85", rx, Inches(2.0), Inches(2), Inches(0.7), size=40, color=INK, bold=True)
text(s, "threshold", rx, Inches(2.62), Inches(2.5), Inches(0.25), size=10, color=MUTED)
for i, (k, v) in enumerate([("Precision", "0.742"), ("Recall", "0.743"), ("True pairs", "1,500")]):
    y = Inches(3.1) + i * Inches(0.42)
    text(s, k, rx, y, Inches(2.0), Inches(0.28), size=10.5, color=MUTED)
    text(s, v, rx + Inches(2.0), y, Inches(1.2), Inches(0.28), size=10.5, color=INK,
         bold=True, align=PP_ALIGN.RIGHT)

text(s, "Top-5 neighbours, same district, exact sparse TF-IDF cosine — the same short list a submitter "
        "sees, not an oracle sweep. Nothing merges automatically; the panel is a review aid.",
     rx, Inches(4.65), Inches(3.85), Inches(1.5), size=10.3, color=MUTED, line_spacing=1.3)
text(s, "PDF blocked in different districts of the same real-world problem caps recall; the sweep measures "
        "what the product does.", rx, Inches(5.85), Inches(3.85), Inches(0.8), size=9,
     color=RGBColor(0x8A, 0x9B, 0xA3), italic=True, line_spacing=1.2)


# --------------------------------------------------------------------------
# 10 — Clustering results
# --------------------------------------------------------------------------
s = add_slide()
header(s, 10, "Measured · clustering", "Character n-grams separate topics best on this corpus")

rows = [
    ("tfidf-char + agglomerative", 0.253, 0.458, True),
    ("tfidf-char + K-Means", 0.048, 0.116, False),
    ("tfidf-word + agglomerative", 0.098, 0.227, False),
    ("tfidf-word + K-Means", 0.000, 0.009, False),
    ("tfidf-word + HDBSCAN", 0.009, 0.244, False),
]
lx, ly = MARGIN, Inches(1.8)
bar_x = lx + Inches(3.75)
max_w = Inches(4.9)
text(s, "ARI vs. generator domain labels  ·  3,000-row sample, k = 12", lx, Inches(1.5),
     Inches(7), Inches(0.3), size=9.5, color=MUTED)
for i, (name, ari, nmi, best) in enumerate(rows):
    y = ly + i * Inches(0.62)
    text(s, name, lx, y + Inches(0.02), Inches(3.6), Inches(0.3), size=11,
         color=INK if best else INK_600, bold=best)
    track = rect(s, bar_x, y + Inches(0.04), max_w, Inches(0.24), fill=SAND_200, radius=0.5)
    track.line.fill.background()
    w = Emu(int(max_w * (ari / 0.30)))
    if ari <= 0:
        w = Inches(0.04)
    bar = rect(s, bar_x, y + Inches(0.04), w, Inches(0.24), fill=TEAL if best else LINE_STRONG,
               radius=0.5)
    bar.line.fill.background()
    text(s, f"{ari:.3f}", bar_x + max_w + Inches(0.12), y + Inches(0.01), Inches(0.8),
         Inches(0.3), size=10.5, color=INK if best else MUTED, bold=best)

# callout
card(s, MARGIN, Inches(5.15), Inches(6.2), Inches(1.45), fill=WHITE)
text(s, "ENGLISH-ONLY SLICE", MARGIN + Inches(0.28), Inches(5.33), Inches(4), Inches(0.25),
     size=8.5, color=TEAL, bold=True)
text(s, "ARI 0.442   ·   NMI 0.546   ·   purity 0.636", MARGIN + Inches(0.28),
     Inches(5.63), Inches(5.6), Inches(0.35), size=15, color=INK, bold=True)
text(s, "Removing the script boundary is the number to quote for lexical quality.", MARGIN + Inches(0.28),
     Inches(6.02), Inches(5.6), Inches(0.4), size=9.5, color=MUTED)

# honest note
card(s, Inches(7.05), Inches(5.15), Inches(5.53), Inches(1.45), fill=SAND_200, line=None)
text(s, "WHAT THIS MEANS", Inches(7.18), Inches(5.33), Inches(5), Inches(0.25), size=8.5,
     color=TEAL, bold=True)
text(s, "The mixed-language partition mostly separates scripts (language ARI 0.175, district −0.001). "
        "A multilingual embedding is the intended fix — it is implemented but not installed here.",
     Inches(7.18), Inches(5.6), Inches(5.2), Inches(0.9), size=9.8, color=INK_600,
     line_spacing=1.22)


# --------------------------------------------------------------------------
# 11 — Priority index
# --------------------------------------------------------------------------
s = add_slide()
header(s, 11, "Explainable ranking", "A priority score you can interrogate")

text(s, "0.30·severity  +  0.25·log(affected)  +  0.20·volume\n+  0.15·district spread  +  0.10·recurrence",
     MARGIN, Inches(1.42), Inches(8.0), Inches(0.62), size=12.5, color=INK, bold=True,
     line_spacing=1.15)

comps = [
    ("Severity", 30, "mean severity of member reports"),
    ("Affected population", 25, "log1p of summed affected people"),
    ("Volume", 20, "log1p of report count"),
    ("District spread", 15, "distinct districts ÷ 24"),
    ("Recurrence", 10, "share of reports already seen in the group"),
]
by = Inches(2.25)
for i, (name, weight, note) in enumerate(comps):
    y = by + i * Inches(0.68)
    text(s, name, MARGIN, y, Inches(2.4), Inches(0.3), size=11.5, color=INK, bold=True)
    text(s, note, MARGIN, y + Inches(0.25), Inches(3.4), Inches(0.28), size=9,
         color=MUTED)
    track_x = MARGIN + Inches(3.6)
    track = rect(s, track_x, y + Inches(0.05), Inches(4.4), Inches(0.24), fill=SAND_200,
                 radius=0.5)
    track.line.fill.background()
    bar = rect(s, track_x, y + Inches(0.05), Emu(int(Inches(4.4) * weight / 30.0)),
               Inches(0.24), fill=TEAL if i == 0 else TEAL_BRIGHT, radius=0.5)
    bar.line.fill.background()
    text(s, f"{weight}%", track_x + Inches(4.55), y + Inches(0.02), Inches(0.8),
         Inches(0.3), size=11, color=INK, bold=True)

# example card
ex = Inches(8.85)
card(s, ex, Inches(1.72), Inches(3.75), Inches(4.5), fill=INK, line=None)
text(s, "WORKED EXAMPLE", ex + Inches(0.3), Inches(1.94), Inches(3), Inches(0.25), size=8.5,
     color=TEAL_BRIGHT, bold=True)
text(s, "Contaminated water,\n6 blocks", ex + Inches(0.3), Inches(2.25), Inches(3.2),
     Inches(0.8), size=15, color=WHITE, bold=True, line_spacing=1.2)
for i, (k, v) in enumerate([("Severity", "0.82"), ("Affected", "0.91"),
                            ("Volume", "0.74"), ("Spread", "0.25"),
                            ("Recurrence", "0.40")]):
    y = Inches(3.15) + i * Inches(0.36)
    text(s, k, ex + Inches(0.3), y, Inches(2.0), Inches(0.28), size=9.5, color=WHITE_70)
    text(s, v, ex + Inches(2.25), y, Inches(1.1), Inches(0.28), size=9.5, color=WHITE,
         bold=True, align=PP_ALIGN.RIGHT)
ln = s.shapes.add_connector(1, ex + Inches(0.3), Inches(4.98), ex + Inches(3.45),
                            Inches(4.98))
ln.line.color.rgb = RGBColor(0x24, 0x46, 0x54)
text(s, "PRIORITY", ex + Inches(0.3), Inches(5.12), Inches(1.5), Inches(0.25), size=8.5,
     color=TEAL_BRIGHT, bold=True)
text(s, "78 / 100", ex + Inches(1.55), Inches(5.05), Inches(1.9), Inches(0.45), size=20,
     color=WHITE, bold=True, align=PP_ALIGN.RIGHT)

text(s, "Every component is normalised to 0–1 across the groups being scored, then weighted — and the\n"
        "breakdown is stored next to the score. A priority number nobody can explain is worthless in a civic product.",
     MARGIN, Inches(5.9), Inches(7.9), Inches(0.8), size=10.5, color=MUTED, line_spacing=1.3)
text(s, "Illustrative component values; the weighting and formula are the implemented defaults.",
     MARGIN, Inches(6.6), Inches(7), Inches(0.3), size=8.5,
     color=RGBColor(0x8A, 0x9B, 0xA3), italic=True)


# --------------------------------------------------------------------------
# 12 — Partner matching
# --------------------------------------------------------------------------
s = add_slide()
header(s, 12, "Explainable matching", "The right partner, with the reasoning attached")

text(s, "0.40·tag overlap  +  0.25·district proximity  +  0.20·severity  +  0.15·capacity",
     MARGIN, Inches(1.52), Inches(11.5), Inches(0.45), size=14, color=INK, bold=True)

mats = [
    ("Capability overlap", "40%", "shared tags ÷ challenge tags"),
    ("District proximity", "25%", "1.0 same district; exp(−km/150) when distance is known"),
    ("Severity", "20%", "the challenge's severity score"),
    ("Partner capacity", "15%", "stated organisational capacity"),
]
for i, (name, pct, note) in enumerate(mats):
    y = Inches(2.2) + i * Inches(0.78)
    text(s, name, MARGIN, y, Inches(2.6), Inches(0.3), size=12, color=INK, bold=True)
    text(s, note, MARGIN, y + Inches(0.27), Inches(4.8), Inches(0.28), size=9, color=MUTED)
    text(s, pct, MARGIN + Inches(5.3), y - Inches(0.04), Inches(1.0), Inches(0.4),
         size=18, color=TEAL, bold=True)

# match card
mx, my = Inches(7.15), Inches(1.8)
card(s, mx, my, Inches(5.45), Inches(4.25), fill=WHITE)
text(s, "PROPOSED MATCH", mx + Inches(0.32), my + Inches(0.26), Inches(4), Inches(0.25),
     size=8.5, color=TEAL, bold=True)
text(s, "Civil Engineering,\nBIT Mesra", mx + Inches(0.32), my + Inches(0.58), Inches(4.2),
     Inches(0.8), size=18, color=INK, bold=True, line_spacing=1.15)
text(s, "0.82", mx + Inches(3.95), my + Inches(0.55), Inches(1.15), Inches(0.55), size=32,
     color=TEAL, bold=True, align=PP_ALIGN.RIGHT)
text(s, "match score", mx + Inches(3.95), my + Inches(1.12), Inches(1.15), Inches(0.25),
     size=8.5, color=MUTED, align=PP_ALIGN.RIGHT)
for i, (k, v) in enumerate([("Water infrastructure ×3 tags", "+0.40"),
                            ("2 districts within 60 km", "+0.25"),
                            ("Severity 0.85", "+0.17"),
                            ("Capacity 0.60", "+0.09")]):
    y = my + Inches(1.55) + i * Inches(0.46)
    rect(s, mx + Inches(0.32), y + Inches(0.07), Inches(0.06), Inches(0.2), fill=TEAL_BRIGHT)
    text(s, k, mx + Inches(0.5), y, Inches(3.35), Inches(0.3), size=10.3, color=INK_600)
    text(s, v, mx + Inches(4.05), y, Inches(1.05), Inches(0.3), size=10.3, color=TEAL,
         bold=True, align=PP_ALIGN.RIGHT)

card(s, MARGIN, Inches(5.45), Inches(6.1), Inches(1.1), fill=SAND_200, line=None)
text(s, "District proximity is exact-district by default: 1.0 when the partner works in a district the "
        "challenge touches. Real distance decay exists but needs a validated centroid table — declaring the "
        "simplification beats inventing distances.",
     MARGIN + Inches(0.28), Inches(5.62), Inches(5.6), Inches(0.85), size=9.5,
     color=INK_600, line_spacing=1.25)
text(s, "The example sentence is illustrative; the weights and four-component breakdown are implemented.",
     MARGIN, Inches(6.66), Inches(6.5), Inches(0.28), size=8.5,
     color=RGBColor(0x8A, 0x9B, 0xA3), italic=True)


# --------------------------------------------------------------------------
# 13 — Engineering quality
# --------------------------------------------------------------------------
s = add_slide()
header(s, 13, "Engineering", "Built to be trusted, not just demoed")

metrics = [
    ("127", "automated tests", "data contract → API → lifecycle"),
    ("1", "command starts the stack", "python scripts/dev.py"),
    ("9", "SQLite tables", "single seam for Postgres"),
    ("0", "containers or queues", "runs on a laptop"),
]
for i, (v, label, note) in enumerate(metrics):
    x = MARGIN + i * Inches(2.98)
    text(s, v, x, Inches(1.62), Inches(2.7), Inches(0.6), size=36, color=INK, bold=True)
    text(s, label, x, Inches(2.22), Inches(2.7), Inches(0.3), size=11.5, color=INK_600,
         bold=True)
    text(s, note, x, Inches(2.55), Inches(2.7), Inches(0.3), size=9, color=MUTED)

checks = [
    ("Reproducibility", "Deterministic corpus generation and evaluation with fixed seeds and documented commands."),
    ("Recovery", "scripts/backup_db.py uses SQLite's online backup API and verifies integrity on both sides."),
    ("CI", "GitHub Actions runs the full test suite on Python 3.12 plus npm run build for the frontend."),
    ("Honesty", "Synthetic rows can never be verified; unmeasured claims are listed as unmeasured, not estimated."),
]
for i, (head, body) in enumerate(checks):
    col, row = i % 2, i // 2
    x = MARGIN + col * Inches(5.95)
    y = Inches(3.2) + row * Inches(1.55)
    card(s, x, y, Inches(5.75), Inches(1.35))
    text(s, head, x + Inches(0.28), y + Inches(0.2), Inches(5.1), Inches(0.3), size=12.5,
         color=INK, bold=True)
    text(s, body, x + Inches(0.28), y + Inches(0.57), Inches(5.15), Inches(0.65),
         size=10, color=MUTED, line_spacing=1.22)

text(s, "Documentation set: DATA · ARCHITECTURE · RESULTS · MASTER_PLAN · VIVA — each stating what was\n"
        "verified, when, and what remains a gap.",
     MARGIN, Inches(6.38), Inches(11.5), Inches(0.45), size=9.5, color=MUTED)


# --------------------------------------------------------------------------
# 14 — Limitations
# --------------------------------------------------------------------------
s = add_slide(INK)
header(s, 14, "Limitations", "What we do not claim", dark=True)

items = [
    ("Synthetic only", "No real Jharkhand complaint data is present. Every metric measures the pipeline on a generator, not field performance."),
    ("SBERT unmeasured", "The multilingual encoder path is implemented but PyTorch is unavailable here, so no TF-IDF vs SBERT comparison exists."),
    ("No human kappa", "Inter-annotator agreement needs two annotators on a 300-complaint sample; it cannot be produced by the evaluator."),
    ("Routing is a ceiling", "TF-IDF + logistic regression scores 1.000 on held-out synthetic data because each domain owns its vocabulary."),
    ("District-blocked dedup", "Candidate generation is capped within districts, so the same problem filed elsewhere is not surfaced."),
]
for i, (head, body) in enumerate(items):
    y = Inches(1.62) + i * Inches(0.98)
    num = f"0{i + 1}"
    text(s, num, MARGIN, y + Inches(0.02), Inches(0.55), Inches(0.3), size=10,
         color=TEAL_BRIGHT, bold=True)
    text(s, head, MARGIN + Inches(0.7), y, Inches(3.1), Inches(0.3), size=13, color=WHITE,
         bold=True)
    text(s, body, MARGIN + Inches(3.95), y - Inches(0.02), Inches(8.1), Inches(0.7),
         size=10.8, color=WHITE_70, line_spacing=1.22)
    if i < len(items) - 1:
        ln = s.shapes.add_connector(1, MARGIN, y + Inches(0.8), SW - MARGIN,
                                    y + Inches(0.8))
        ln.line.color.rgb = RGBColor(0x1E, 0x3B, 0x49)
        ln.line.width = Pt(0.5)

text(s, "Naming a gap is part of the result. The paper reports these conditions next to every number.",
     MARGIN, Inches(6.55), Inches(11), Inches(0.3), size=11, color=TEAL_BRIGHT,
     italic=True)


# --------------------------------------------------------------------------
# 15 — Roadmap
# --------------------------------------------------------------------------
s = add_slide()
header(s, 15, "Roadmap", "From a defensible prototype to a deployable service")

phases = [
    ("Now", "Prototype", [
        "Synthetic corpus and measured baselines",
        "Full-stack demo with all four audiences",
        "SQLite persistence, 127 tests, CI",
    ], TEAL),
    ("Next", "Phase 2", [
        "PostgreSQL + pgvector schema",
        "Sentence-BERT multilingual embeddings",
        "Async re-clustering worker",
        "Real-text benchmark ingestion",
    ], AMBER),
    ("Then", "Pilot", [
        "Official portal data agreement",
        "Human annotation and kappa study",
        "Partner onboarding and outcome tracking",
        "Shared rate limiting, deployment",
    ], INK_600),
]
cw = Inches(3.9)
for i, (tag, name, points, accent) in enumerate(phases):
    x = MARGIN + i * (cw + Inches(0.21))
    card(s, x, Inches(1.62), cw, Inches(4.1))
    rect(s, x, Inches(1.62), cw, Inches(0.07), fill=accent)
    text(s, tag.upper(), x + Inches(0.3), Inches(1.88), Inches(3), Inches(0.25), size=8.5,
         color=accent, bold=True)
    text(s, name, x + Inches(0.3), Inches(2.18), cw - Inches(0.5), Inches(0.4), size=17,
         color=INK, bold=True)
    bullets(s, points, x + Inches(0.3), Inches(2.72), cw - Inches(0.55), Inches(2.7),
            size=10.6, gap=9, bullet_color=accent)

card(s, MARGIN, Inches(6.05), CONTENT_W, Inches(0.6), fill=SAND_200, line=None)
text(s, "Phase 2 is gated on a reachable DATABASE_URL and a real-text benchmark — not on more UI.",
     MARGIN + Inches(0.3), Inches(6.18), Inches(11.5), Inches(0.3), size=10.5,
     color=INK_600)


# --------------------------------------------------------------------------
# 16 — Closing
# --------------------------------------------------------------------------
s = add_slide(INK)
for gx in range(0, 14):
    ln = s.shapes.add_connector(1, Inches(gx * 1.0), 0, Inches(gx * 1.0), SH)
    ln.line.color.rgb = RGBColor(0x14, 0x2E, 0x3B)
    ln.line.width = Pt(0.5)
oval(s, Inches(8.6), Inches(2.4), Inches(7.6), Inches(7.6), TEAL, alpha=14)

text(s, "THANK YOU", MARGIN, Inches(1.5), Inches(8), Inches(0.3), size=10.5,
     color=TEAL_BRIGHT, bold=True, caps=True)
text(s, "Every complaint is a signal.\nNow they add up to something.", MARGIN, Inches(1.9),
     Inches(8.6), Inches(2.0), size=40, color=WHITE, bold=True, line_spacing=1.05)
text(s, "ChallengeMap  ·  Jharkhand civic challenge discovery\n"
        "FastAPI + Next.js prototype  ·  measured on a seeded synthetic corpus",
     MARGIN, Inches(4.25), Inches(8.4), Inches(0.8), size=13, color=WHITE_70,
     line_spacing=1.4)

ln = s.shapes.add_connector(1, MARGIN, Inches(5.35), SW - MARGIN, Inches(5.35))
ln.line.color.rgb = RGBColor(0x24, 0x46, 0x54)
for i, (k, v) in enumerate([
    ("Start the stack", "python scripts/dev.py"),
    ("Read the results", "docs/RESULTS.md"),
    ("Explore the API", "localhost:8000/docs"),
]):
    x = MARGIN + Inches(4.0) * i
    text(s, k.upper(), x, Inches(5.55), Inches(3.5), Inches(0.22), size=8.5,
         color=TEAL_BRIGHT, bold=True)
    text(s, v, x, Inches(5.82), Inches(3.7), Inches(0.3), size=11, color=WHITE)

text(s, "Built with honesty about what is measured. December 2026.", MARGIN, Inches(6.5),
     Inches(9), Inches(0.3), size=9.5, color=RGBColor(0x6F, 0x86, 0x90), italic=True)


out = Path(__file__).resolve().parent.parent / "ChallengeMap-Overview.pptx"
prs.save(out)
print(f"wrote {out} ({len(prs.slides)} slides)")
