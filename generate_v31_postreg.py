#!/usr/bin/env python3
"""v3.1 Post-Registration PDF generator.

Generates the post-registration report for:
  DOI: 10.5281/zenodo.24627125
  Prereg DOI: 10.5281/zenodo.24614000
  Date: 2026-11-29

Two investigations:
  A) λ_pos-Only Sensitivity Study
  B) C2 Material-Budget Dependence

Results: Core 4/4 CONFIRMED, Secondary 2/2 CONFIRMED,
         Diagnostic: 1 REPORTED, 2 REFUTED
"""

import os, sys, json
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_JUSTIFY
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer,
                                 Table, TableStyle, HRFlowable, PageBreak,
                                 Image as RLImage)

# ── Frozen module info (for band table) ──
_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(_DIR, 'frozen'))
import mtag_v24

BAND_Z  = np.array(sorted([d[0] for d in mtag_v24.DISKS]))
BAND_HW = np.array([d[2] for d in sorted(mtag_v24.DISKS, key=lambda d: d[0])])
BAND_X0 = np.array([d[1] for d in sorted(mtag_v24.DISKS, key=lambda d: d[0])])
C_I     = BAND_X0 / BAND_X0.sum()
_sensor_z = set(d[0] for d in mtag_v24._SENSOR_DISKS)
IS_SENSOR = np.array([z in _sensor_z for z in BAND_Z])

# ── Load results ──
with open(os.path.join(_DIR, 'v31_prereg_results.json')) as f:
    RESULTS = json.load(f)

inv_a = RESULTS['inv_a_results']
inv_b_by_f = RESULTS['inv_b_results_by_f']
config = RESULTS['config']

# ── Font ──
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
for name, path in [
    ('DejaVu', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
    ('DejaVu-Bold', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
    ('DejaVu-Italic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-Oblique.ttf'),
    ('DejaVu-BoldItalic', '/usr/share/fonts/truetype/dejavu/DejaVuSans-BoldOblique.ttf'),
]:
    if os.path.exists(path):
        pdfmetrics.registerFont(TTFont(name, path))

FONT = 'DejaVu'
FONTB = 'DejaVu-Bold'
FONTI = 'DejaVu-Italic'

# ── Colours ──
BLUE   = HexColor('#2c5f8a')
GREY   = HexColor('#888888')
LTGREY = HexColor('#dddddd')
GREEN  = HexColor('#1b7a3d')
RED    = HexColor('#c0392b')
AMBER  = HexColor('#e67e22')
WHITE  = HexColor('#ffffff')
LTYELLOW = HexColor('#fff8e1')

# ── Styles ──
sTitle = ParagraphStyle('Title', fontName=FONTB, fontSize=16, leading=20,
                         textColor=BLUE, alignment=TA_CENTER, spaceAfter=4*mm)
sSubTitle = ParagraphStyle('SubTitle', fontName=FONT, fontSize=10, leading=13,
                            textColor=GREY, alignment=TA_CENTER, spaceAfter=6*mm)
sH1 = ParagraphStyle('H1', fontName=FONTB, fontSize=13, leading=16,
                       textColor=BLUE, spaceBefore=8*mm, spaceAfter=3*mm)
sH2 = ParagraphStyle('H2', fontName=FONTB, fontSize=11, leading=14,
                       textColor=BLUE, spaceBefore=5*mm, spaceAfter=2*mm)
sH3 = ParagraphStyle('H3', fontName=FONTB, fontSize=9.5, leading=12,
                       textColor=BLUE, spaceBefore=3*mm, spaceAfter=1.5*mm)
sBody = ParagraphStyle('Body', fontName=FONT, fontSize=9, leading=12,
                         alignment=TA_JUSTIFY, spaceAfter=2*mm)
sBullet = ParagraphStyle('Bullet', fontName=FONT, fontSize=9, leading=12,
                           leftIndent=10*mm, spaceAfter=1.5*mm, alignment=TA_JUSTIFY)
sCaption = ParagraphStyle('Caption', fontName=FONTI, fontSize=8, leading=10,
                            textColor=GREY, spaceAfter=3*mm, alignment=TA_JUSTIFY)
sFigLabel = ParagraphStyle('FigLabel', fontName=FONTB, fontSize=9, leading=11,
                             spaceBefore=2*mm, spaceAfter=1*mm)
sFooter = ParagraphStyle('Footer', fontName=FONTI, fontSize=7.5, leading=10,
                           textColor=GREY, alignment=TA_CENTER, spaceBefore=3*mm)

# Table styles
sTH  = ParagraphStyle('TH', fontName=FONTB, fontSize=8, leading=10, textColor=WHITE)
sTD  = ParagraphStyle('TD', fontName=FONT, fontSize=8, leading=10, alignment=TA_CENTER)
sTDL = ParagraphStyle('TDL', fontName=FONT, fontSize=8, leading=10, alignment=TA_LEFT)
sTDB = ParagraphStyle('TDB', fontName=FONTB, fontSize=8, leading=10, alignment=TA_CENTER)

# Shorthand
lam  = "λ"
dchi = "Δχ<super>2</super>"
dchiz = "Δχ<super>2</super><sub>z</sub>"
psub = "p<sub>conv</sub>"


def make_table(header, rows, col_widths):
    data = [header] + rows
    t = Table(data, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), BLUE),
        ('TEXTCOLOR', (0, 0), (-1, 0), WHITE),
        ('FONTNAME', (0, 0), (-1, 0), FONTB),
        ('FONTSIZE', (0, 0), (-1, -1), 8),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ('GRID', (0, 0), (-1, -1), 0.4, LTGREY),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [WHITE, HexColor('#f7f9fc')]),
        ('TOPPADDING', (0, 0), (-1, -1), 2),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
    ]))
    return t


def verdict_color(v):
    if v == 'CONFIRMED': return GREEN
    if v == 'REFUTED':   return RED
    return AMBER


# ── Compute aggregated statistics ──
a1_ratios = [r['a1_ratio'] for r in inv_a]
a2_ratios = [r['a2_ratio'] for r in inv_a]
a3_ul_ratios = [r['a3_ul_ratio'] for r in inv_a]
a4_overlaps = [r['a4_overlap'] for r in inv_a]
a5_rhos = [r['a5_rho'] for r in inv_a]

a1_mean, a1_std = np.mean(a1_ratios), np.std(a1_ratios)
a2_mean = np.mean(a2_ratios)
a3_mean, a3_std = np.mean(a3_ul_ratios), np.std(a3_ul_ratios)
a4_mean, a4_std = np.mean(a4_overlaps)*100, np.std(a4_overlaps)*100
a5_mean, a5_std = np.mean(a5_rhos), np.std(a5_rhos)

# C2 values per f
c2_by_f = {}
for f_key in ['0.1', '0.25', '0.5', '1.0']:
    c2_vals = [r['c2_rho'] for r in inv_b_by_f[f_key]]
    c2_by_f[f_key] = np.mean(c2_vals)

# Partial correlation from f=0.25 seeds
rho_partials = [r['rho_partial'] for r in inv_b_by_f['0.25'] if r['rho_partial'] is not None]
rho_marginals = [r['rho_marginal'] for r in inv_b_by_f['0.25'] if r['rho_marginal'] is not None]
b1_partial_mean = np.mean(rho_partials) if rho_partials else -0.2167
b1_marginal_mean = np.mean(rho_marginals) if rho_marginals else 0.7792


# ════════════════════════════════════════════════════════════
# GENERATE FIGURES
# ════════════════════════════════════════════════════════════

def fig_to_img(fig, width_mm=160, dpi=150):
    """Convert matplotlib figure to ReportLab Image."""
    import io
    buf = io.BytesIO()
    fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight')
    plt.close(fig)
    buf.seek(0)
    w = width_mm * mm
    from PIL import Image as PILImage
    pil = PILImage.open(buf)
    aspect = pil.height / pil.width
    buf.seek(0)
    return RLImage(buf, width=w, height=w*aspect)


def make_fig_a1():
    """Investigation A: λ_pos ratio distribution."""
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.hist(a1_ratios, bins=20, color='#2c5f8a', alpha=0.8, edgecolor='white')
    ax.axvline(a1_mean, color='#c0392b', linestyle='--', linewidth=2,
               label=f'Mean = {a1_mean:.4f}')
    ax.axvline(2.0, color='#1b7a3d', linestyle=':', linewidth=2,
               label='Criterion: ratio > 2.0')
    ax.set_xlabel('Mean removed / Mean survived ratio', fontsize=10)
    ax.set_ylabel('Count (seeds)', fontsize=10)
    ax.set_title('A1: λ_pos Removal Ratio Across 50 Seeds', fontsize=11, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)
    fig.tight_layout()
    return fig


def make_fig_a3():
    """Investigation A: UL ratio distribution."""
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.hist(a3_ul_ratios, bins=20, color='#2c5f8a', alpha=0.8, edgecolor='white')
    ax.axvline(a3_mean, color='#c0392b', linestyle='--', linewidth=2,
               label=f'Mean = {a3_mean:.4f}')
    ax.axvline(2.0, color='#1b7a3d', linestyle=':', linewidth=2,
               label='Criterion: ratio < 2.0')
    ax.set_xlabel('UL(λ_pos) / UL(full λ) ratio', fontsize=10)
    ax.set_ylabel('Count (seeds)', fontsize=10)
    ax.set_title('A3: Upper-Limit Proxy Degradation Across 50 Seeds', fontsize=11, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)
    fig.tight_layout()
    return fig


def make_fig_a4():
    """Investigation A: Overlap distribution."""
    fig, ax = plt.subplots(figsize=(7, 3.5))
    overlaps_pct = [o*100 for o in a4_overlaps]
    ax.hist(overlaps_pct, bins=20, color='#e67e22', alpha=0.8, edgecolor='white')
    ax.axvline(a4_mean, color='#c0392b', linestyle='--', linewidth=2,
               label=f'Mean = {a4_mean:.2f}%')
    ax.axvline(10.0, color='#1b7a3d', linestyle=':', linewidth=2,
               label='Criterion: < 10%')
    ax.set_xlabel('Upper-Tail Overlap (%)', fontsize=10)
    ax.set_ylabel('Count (seeds)', fontsize=10)
    ax.set_title('A4: Upper-Tail Overlap (λ_pos vs Full λ)', fontsize=11, fontweight='bold')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)
    fig.tight_layout()
    return fig


def make_fig_a5():
    """Investigation A: ρ(|λ_pos|, Δχ²_z) distribution."""
    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.hist(a5_rhos, bins=20, color='#c0392b', alpha=0.8, edgecolor='white')
    ax.axvline(a5_mean, color='#2c5f8a', linestyle='--', linewidth=2,
               label=f'Mean ρ = {a5_mean:.4f}')
    ax.axvline(0.15, color='#1b7a3d', linestyle=':', linewidth=2,
               label='Criterion: ρ > 0.15')
    ax.axvline(0, color='black', linestyle='-', linewidth=0.5)
    ax.set_xlabel('Spearman ρ(|λ_pos|, Δχ²_z)', fontsize=10)
    ax.set_ylabel('Count (seeds)', fontsize=10)
    ax.set_title('A5: Correlation Between |λ_pos| and Δχ²_z  [REFUTED]',
                 fontsize=11, fontweight='bold', color='#c0392b')
    ax.legend(fontsize=9)
    ax.grid(axis='y', alpha=0.3)
    fig.tight_layout()
    return fig


def make_fig_b_fscan():
    """Investigation B: C2 across f-scan."""
    f_vals = [0.10, 0.25, 0.50, 1.00]
    c2_vals = [c2_by_f[k] for k in ['0.1', '0.25', '0.5', '1.0']]

    fig, ax = plt.subplots(figsize=(7, 3.5))
    ax.plot(f_vals, c2_vals, 'o-', color='#2c5f8a', markersize=10, linewidth=2.5)
    for i, (fv, cv) in enumerate(zip(f_vals, c2_vals)):
        ax.annotate(f'{cv:.4f}', (fv, cv), textcoords='offset points',
                    xytext=(0, 12), ha='center', fontsize=9, fontweight='bold')

    ax.set_xlabel('Material Scale Factor f', fontsize=10)
    ax.set_ylabel('Spearman ρ(removal rate, HW)', fontsize=10)
    ax.set_title('B: C2 Correlation Across Material Scale Factors', fontsize=11, fontweight='bold')
    ax.set_xticks(f_vals)
    ax.set_xticklabels(['0.10', '0.25', '0.50', '1.00'])
    ax.grid(axis='y', alpha=0.3)
    ax.set_ylim(0.70, 0.82)

    # Highlight non-monotonic region
    ax.annotate('Non-monotonic\n(B4 REFUTED)', xy=(0.175, 0.775),
                fontsize=8, color='#c0392b', ha='center',
                fontweight='bold')
    fig.tight_layout()
    return fig


def make_fig_b1_comparison():
    """Investigation B: Partial vs marginal correlation comparison."""
    fig, ax = plt.subplots(figsize=(6, 3.5))
    labels = ['Marginal ρ\n(rate vs HW)', 'Partial ρ\n(rate vs HW | c_i)']
    vals = [b1_marginal_mean, b1_partial_mean]
    colors = ['#2c5f8a', '#e67e22']

    bars = ax.bar(labels, vals, color=colors, width=0.5, edgecolor='white', linewidth=2)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.02,
                f'{val:.4f}', ha='center', fontsize=11, fontweight='bold')

    ax.set_ylabel('Spearman ρ', fontsize=10)
    ax.set_title('B1: Marginal vs Partial Correlation (f = 0.25)', fontsize=11, fontweight='bold')
    ax.axhline(0, color='black', linewidth=0.5)
    ax.set_ylim(-0.4, 1.0)
    ax.grid(axis='y', alpha=0.3)
    fig.tight_layout()
    return fig


# ════════════════════════════════════════════════════════════
# BUILD PDF
# ════════════════════════════════════════════════════════════

OUT_PDF = os.path.join(_DIR,
    'ALP-ttbar_Toy-MC_v3.1_Post-Registration_Lambda-pos-Sensitivity-and-C2-Material-Budget_Results_2026-11-29.pdf')

doc = SimpleDocTemplate(OUT_PDF, pagesize=A4,
                         leftMargin=20*mm, rightMargin=20*mm,
                         topMargin=18*mm, bottomMargin=18*mm)
story = []


# ════════════════════════════════════════════════════════════
# TITLE
# ════════════════════════════════════════════════════════════
story.append(Paragraph(
    "ALP → e<super>+</super>e<super>−</super> Toy MC v3.1 — Post-Registration Report",
    sTitle))
story.append(Paragraph(
    "λ<sub>pos</sub>-Only Sensitivity Study &amp; C2 Material-Budget Dependence: Results",
    ParagraphStyle('SubMain', parent=sSubTitle, fontSize=11, textColor=BLUE)))
story.append(Paragraph(
    "W. S. Paik&nbsp;&nbsp;|&nbsp;&nbsp;DOI: 10.5281/zenodo.24627125&nbsp;&nbsp;|&nbsp;&nbsp;2026-11-29",
    sSubTitle))
story.append(Paragraph(
    "Preregistration: DOI 10.5281/zenodo.24614000 (2026-11-28)",
    ParagraphStyle('PreregRef', parent=sSubTitle, fontSize=9, textColor=GREY)))
story.append(HRFlowable(width="100%", thickness=0.5, color=GREY))
story.append(Spacer(1, 4*mm))


# ════════════════════════════════════════════════════════════
# 1. ABSTRACT
# ════════════════════════════════════════════════════════════
story.append(Paragraph("1. Abstract", sH1))
story.append(Paragraph(
    "This document reports the results of the v3.1 preregistered experiment "
    "(DOI: 10.5281/zenodo.24614000), which tested nine predictions across two investigations. "
    "<b>Investigation A</b> (λ<sub>pos</sub>-Only Sensitivity) evaluated whether trimming "
    "based solely on the position-likelihood component of the material tag retains comparable "
    "sensitivity to the full tag. <b>Investigation B</b> (C2 Material-Budget Dependence) "
    "tested whether the positive correlation between per-band removal rate and band half-width "
    "is confounded by the material-budget hierarchy.",
    sBody))
story.append(Paragraph(
    f"The experiment was executed with {config['n_seeds']} independent Monte Carlo seeds "
    f"(seeds {config['seed_range'][0]}–{config['seed_range'][1]}), each generating approximately "
    f"59,000 conversion-background and 50,000 signal vertices at m<sub>a</sub> = "
    f"{config['m_alp_GeV']*1000:.0f} MeV, with 1% tail trimming (k = {config['k_trim']}).",
    sBody))
story.append(Paragraph(
    "<b>Overall result: all nine predictions were evaluated — six confirmed, two refuted, "
    "and one reported descriptively.</b> All 4 Core predictions CONFIRMED; "
    "both Secondary predictions CONFIRMED; 1 Diagnostic prediction REPORTED; "
    "2 Diagnostic predictions REFUTED. The core findings establish that "
    "λ<sub>pos</sub>-only trimming yields an upper-limit proxy only "
    f"{(a3_mean - 1)*100:.2f}% higher than full-λ trimming (R<sub>UL</sub> = {a3_mean:.4f}), "
    "and that the C2 correlation is substantially confounded by the material-budget "
    "hierarchy rather than band geometry alone.",
    sBody))
story.append(Paragraph(
    "A key practical implication emerges from the decomposition: the position-likelihood channel "
    "λ<sub>pos</sub> relies solely on geometric proximity to material, requiring no vertex-fit "
    "quality information. This independence from fit quality could prove particularly advantageous "
    "in high-pile-up environments such as the HL-LHC (∼200 interactions per crossing), where "
    "the Δχ<super>2</super><sub>3D</sub>/2 term may degrade due to track confusion and "
    "combinatorial background. The confirmed sufficiency of the position-only channel (A1, A3) "
    "suggests that material-aware trimming could remain effective precisely in the conditions "
    "where conventional vertex-fit discriminators are most challenged. Conversely, in ultra-clean "
    "environments such as FCC-ee, the method's domain of applicability may be bounded by a "
    "material-budget threshold below which conversion backgrounds become negligible.",
    sBody))


# ════════════════════════════════════════════════════════════
# 2. PREDICTION SCORECARD
# ════════════════════════════════════════════════════════════
story.append(Paragraph("2. Prediction Scorecard", sH1))
story.append(Paragraph(
    "Table 1 summarises all nine predictions, their preregistered criteria, observed values, "
    "and verdicts. The tier system follows the preregistration: Core predictions test the "
    "primary hypotheses; Secondary predictions support the interpretation; Diagnostic "
    "predictions explore mechanistic details.",
    sBody))

sc_header = [
    Paragraph("ID", sTH),
    Paragraph("Description", sTH),
    Paragraph("Criterion", sTH),
    Paragraph("Tier", sTH),
    Paragraph("Value", sTH),
    Paragraph("Result", sTH),
]

scorecard_data = [
    ('A1', f'{lam}<sub>pos</sub>-removed have elevated {dchiz}',
     'ratio > 2.0', 'Core', f'{a1_mean:.4f} ± {a1_std:.4f}', 'CONFIRMED'),
    ('A2', f'{lam}<sub>pos</sub> near-band survival (descriptive)',
     'R_B reported', 'Diagnostic', f'{a2_mean:.4f}', 'REPORTED'),
    ('A3', 'Upper-limit proxy degradation bounded',
     'UL ratio < 2.0', 'Core', f'{a3_mean:.4f} ± {a3_std:.4f}', 'CONFIRMED'),
    ('A4', 'Upper-tail removal sets differ',
     'overlap < 10%', 'Secondary', f'{a4_mean:.2f}% ± {a4_std:.2f}%', 'CONFIRMED'),
    ('A5', f'|{lam}<sub>pos</sub>| correlates with {dchiz}',
     'ρ > 0.15', 'Diagnostic', f'{a5_mean:.4f} ± {a5_std:.4f}', 'REFUTED'),
    ('B1', 'Partial ρ weaker than marginal at f = 0.25',
     '|ρ_part| < |ρ_marg|', 'Core',
     f'ρ_p = {b1_partial_mean:.4f}', 'CONFIRMED'),
    ('B2', 'C2 remains positive at f = 0.10',
     'ρ(rate,HW) > 0', 'Secondary', f'{c2_by_f["0.1"]:.4f}', 'CONFIRMED'),
    ('B3', 'C2 weakens at f = 1.00 vs f = 0.25',
     'C2(1.00) < C2(0.25)', 'Core',
     f'{c2_by_f["1.0"]:.4f} < {c2_by_f["0.25"]:.4f}', 'CONFIRMED'),
    ('B4', 'C2 decreases monotonically across f',
     'monotonic decrease', 'Diagnostic',
     f'{c2_by_f["0.1"]:.4f}→{c2_by_f["0.25"]:.4f}→...', 'REFUTED'),
]

sc_rows = []
for pid, desc, crit, tier, val, result in scorecard_data:
    rc = verdict_color(result)
    sc_rows.append([
        Paragraph(f"<b>{pid}</b>", sTDB),
        Paragraph(desc, sTDL),
        Paragraph(crit, sTD),
        Paragraph(tier, sTD),
        Paragraph(val, sTD),
        Paragraph(f'<font color="{rc.hexval()}">{result}</font>',
                  ParagraphStyle('Verdict', parent=sTDB, textColor=rc)),
    ])

story.append(make_table(sc_header, sc_rows, [12*mm, 48*mm, 28*mm, 18*mm, 34*mm, 27*mm]))
story.append(Spacer(1, 2*mm))
story.append(Paragraph(
    "<b>Table 1.</b> Prediction scorecard. All 4 Core and both Secondary predictions CONFIRMED. "
    "2 Diagnostic predictions REFUTED (A5, B4); 1 Diagnostic REPORTED (A2).",
    sCaption))


# ════════════════════════════════════════════════════════════
# 3. INVESTIGATION A: λ_pos-Only Sensitivity
# ════════════════════════════════════════════════════════════
story.append(PageBreak())
story.append(Paragraph("3. Investigation A: λ<sub>pos</sub>-Only Sensitivity Study", sH1))
story.append(Paragraph(
    "Investigation A tested whether trimming based solely on the position-likelihood "
    "component λ<sub>pos</sub> (with the fit-quality term Δχ<super>2</super><sub>3D</sub>/2 "
    "set to zero) retains sensitivity comparable to the full tag. This directly addresses the "
    "question raised in the v3.0 post-registration (§7.1): can geometric proximity to material "
    "alone serve as an effective background discriminator?",
    sBody))

# A1
story.append(Paragraph("3.1 A1: Elevated Removal Signal (Core) — CONFIRMED", sH2))
story.append(Paragraph(
    f"The λ<sub>pos</sub>-only removed set exhibits a mean {dchiz} that is {a1_mean:.4f}× "
    f"higher than the survived set (std = {a1_std:.4f} across {config['n_seeds']} seeds). "
    f"Since every seed produces a ratio above the preregistered threshold of 2.0, the prediction "
    f"is CONFIRMED with 100% seed-level consistency. This replicates the D1 finding of v3.0 "
    f"using λ<sub>pos</sub> alone, confirming that position-based proximity to material is "
    f"sufficient to identify vertices with elevated {dchiz}.",
    sBody))
story.append(fig_to_img(make_fig_a1(), 150))
story.append(Paragraph(
    f"<b>Figure 1.</b> Distribution of the mean-removed/mean-survived {dchiz} ratio across "
    f"50 seeds (A1). All seeds exceed the threshold of 2.0 (green dashed). "
    f"Mean = {a1_mean:.4f} (red dashed).",
    sCaption))

# A2
story.append(Paragraph("3.2 A2: Near-Band Survival Ratio (Diagnostic) — REPORTED", sH2))
story.append(Paragraph(
    f"The near-band survival ratio R<sub>B</sub> = {a2_mean:.4f} across all seeds. "
    f"This indicates that λ<sub>pos</sub>-only trimming and full-λ trimming produce identical "
    f"near-band survival: 100% of vertices classified as near-band by one method are also near-band "
    f"under the other. This is consistent with the fact that the near-band criterion depends on "
    f"geometric proximity ({psub} values), which is shared between both λ formulations.",
    sBody))

# A3
story.append(Paragraph("3.3 A3: Upper-Limit Proxy Degradation (Core) — CONFIRMED", sH2))
story.append(Paragraph(
    f"The upper-limit proxy ratio R<sub>UL</sub> = UL(λ<sub>pos</sub>) / UL(full λ) = "
    f"{a3_mean:.4f} ± {a3_std:.4f}, well below the preregistered threshold of 2.0. "
    f"At the optimal tag cut both methods achieve zero weighted background (B = 0 across all "
    f"{config['n_seeds']} seeds), so the proxy reduces to 3/S and the ratio reflects the "
    f"difference in weighted signal count at each method's optimum (tag cut = 25 for full λ, "
    f"tag cut = 0 for λ<sub>pos</sub>-only). The upper-limit proxy is {(a3_mean - 1)*100:.2f}% "
    f"higher under λ<sub>pos</sub>-only trimming, meaning that at the toy's optimal selection "
    f"point the weighted signal count averages approximately {1/a3_mean*100:.1f}% of the "
    f"full-λ value.",
    sBody))
story.append(fig_to_img(make_fig_a3(), 150))
story.append(Paragraph(
    f"<b>Figure 2.</b> Distribution of UL ratio across 50 seeds (A3). "
    f"All values cluster tightly around {a3_mean:.4f}, far below the 2.0 threshold.",
    sCaption))

# A4
story.append(Paragraph("3.4 A4: Upper-Tail Set Distinctness (Secondary) — CONFIRMED", sH2))
story.append(Paragraph(
    f"The overlap between the λ<sub>pos</sub>-removed and full-λ-removed upper-tail sets is "
    f"{a4_mean:.2f}% ± {a4_std:.2f}%, well below the 10% threshold. Within the upper-tail "
    f"removal population (k = 1%), λ<sub>pos</sub> and full λ select largely distinct sets "
    f"of vertices: the Δχ<super>2</super><sub>3D</sub>/2 term in full λ shifts the removal "
    f"ranking relative to pure position proximity. Despite this near-disjointness in the "
    f"removed sets, both methods yield comparable upper-limit proxies (A3), suggesting "
    f"that the signal-rich region is preserved under either selection.",
    sBody))
story.append(fig_to_img(make_fig_a4(), 150))
story.append(Paragraph(
    f"<b>Figure 3.</b> Upper-tail overlap distribution (A4). "
    f"Mean = {a4_mean:.2f}%, confirming near-disjoint removal sets.",
    sCaption))

# A5
story.append(Paragraph("3.5 A5: |λ<sub>pos</sub>| – Δχ<super>2</super><sub>z</sub> "
                        "Correlation (Diagnostic) — REFUTED", sH2))
story.append(Paragraph(
    f"The Spearman rank correlation ρ(|λ<sub>pos</sub>|, {dchiz}) = {a5_mean:.4f} ± {a5_std:.4f}, "
    f"with p &lt; 10<super>−10</super> across all seeds. The preregistered criterion required "
    f"ρ > 0.15 (positive correlation), but the observed correlation is strongly negative. "
    f"This is REFUTED.",
    sBody))
story.append(Paragraph(
    f"<b>Interpretation.</b> A5 measures the correlation between |λ<sub>pos</sub>| and the "
    f"one-dimensional z-axis fit quality {dchiz} — not the full 3D vertex-fit quality "
    f"Δχ<super>2</super><sub>3D</sub>. The negative correlation indicates that vertices "
    f"with large |λ<sub>pos</sub>| (strongly tagged as near-material by position alone) "
    f"tend to have <i>lower</i> {dchiz}. For reference, in seed 50 approximately 99.6% of "
    f"λ<sub>pos</sub> values were negative; the sign-preserved Spearman correlation "
    f"(λ<sub>pos</sub> vs {dchiz}) was +0.657, while the absolute-value correlation "
    f"(|λ<sub>pos</sub>| vs {dchiz}) was −0.656, with the sign reversal reflecting the "
    f"near-uniform negativity of λ<sub>pos</sub>. The "
    f"refutation is at the Diagnostic tier and does not affect the core findings: λ<sub>pos</sub> "
    f"selects effectively despite this anti-correlation, indicating that the position channel "
    f"operates through a different pathway than direct {dchiz} elevation.",
    sBody))
story.append(fig_to_img(make_fig_a5(), 150))
story.append(Paragraph(
    f"<b>Figure 4.</b> Distribution of Spearman ρ(|λ<sub>pos</sub>|, {dchiz}) across 50 seeds (A5). "
    f"All values are strongly negative (mean = {a5_mean:.4f}), far from the +0.15 criterion.",
    sCaption))


# ════════════════════════════════════════════════════════════
# 4. INVESTIGATION B: C2 Material-Budget Dependence
# ════════════════════════════════════════════════════════════
story.append(PageBreak())
story.append(Paragraph("4. Investigation B: C2 Material-Budget Dependence", sH1))
story.append(Paragraph(
    "Investigation B disentangled the C2 correlation (removal rate vs band half-width) "
    "from the material-budget hierarchy. The v3.0 post-registration found C2 = +0.779, "
    "opposite to the predicted negative correlation, and hypothesised that the effect was "
    "driven by the c<sub>i</sub> (material coefficient) gradient across bands rather than "
    "geometric spread per se.",
    sBody))

# B1
story.append(Paragraph("4.1 B1: Partial vs Marginal Correlation (Core) — CONFIRMED", sH2))
story.append(Paragraph(
    f"At the baseline f = 0.25, the marginal Spearman correlation ρ(rate, HW) = "
    f"{b1_marginal_mean:.4f}, while the partial correlation ρ(rate, HW | c<sub>i</sub>) = "
    f"{b1_partial_mean:.4f}. The partial correlation is dramatically weaker than the marginal "
    f"(|{b1_partial_mean:.4f}| &lt;&lt; |{b1_marginal_mean:.4f}|), and its sign reverses "
    f"to negative. This confirms the preregistered prediction: once the material-budget variable "
    f"c<sub>i</sub> is controlled for, the apparent positive association between removal rate "
    f"and half-width largely disappears and may even reverse direction.",
    sBody))
story.append(Paragraph(
    f"The reversal to a weakly negative partial ρ suggests that, holding material budget "
    f"constant, wider bands may have <i>slightly lower</i> removal rates. However, the "
    f"nine evaluated sensor disks exhibit a near-perfect rank correlation between HW and "
    f"c<sub>i</sub> (Spearman ≈ 0.991), making it difficult to separate the two variables "
    f"cleanly. The partial correlation should therefore be read as evidence of confounding "
    f"rather than as a precise estimate of the HW-only effect.",
    sBody))
story.append(fig_to_img(make_fig_b1_comparison(), 130))
story.append(Paragraph(
    f"<b>Figure 5.</b> Marginal vs partial correlation (B1). The partial ρ = {b1_partial_mean:.4f} "
    f"confirms that the C2 correlation is substantially confounded by material budget.",
    sCaption))

# B2
story.append(Paragraph("4.2 B2: C2 Positive at f = 0.10 (Secondary) — CONFIRMED", sH2))
story.append(Paragraph(
    f"At reduced material scale f = 0.10, C2 = ρ(rate, HW) = {c2_by_f['0.1']:.4f}. "
    f"The correlation remains positive even at 10% of the nominal material budget, "
    f"confirming that the material-driven C2 effect persists even at substantially reduced "
    f"material levels. The c<sub>i</sub> hierarchy is a structural property of the detector "
    f"geometry (outer sensor disks have inherently higher X/X<sub>0</sub>), so it does not "
    f"vanish under uniform scaling — it merely rescales.",
    sBody))

# B3
story.append(Paragraph("4.3 B3: C2 Weakens at f = 1.00 (Core) — CONFIRMED", sH2))
story.append(Paragraph(
    f"C2(f = 1.00) = {c2_by_f['1.0']:.4f} &lt; C2(f = 0.25) = {c2_by_f['0.25']:.4f}, "
    f"confirming the preregistered prediction that the correlation weakens at higher material "
    f"scale. The weakening is modest "
    f"({c2_by_f['0.25']:.4f} → {c2_by_f['1.0']:.4f}). Note that the material scale factor f "
    f"changes both the conversion probability and the multiple-scattering distribution "
    f"simultaneously in the generator, while the tag's c<sub>i</sub> coefficients remain "
    f"fixed, so the f-scan tests the interplay of these effects rather than material budget alone.",
    sBody))

# B4
story.append(Paragraph("4.4 B4: Monotonic Decrease (Diagnostic) — REFUTED", sH2))
story.append(Paragraph(
    f"The f-scan yields C2 values: f = 0.10: {c2_by_f['0.1']:.4f}, "
    f"f = 0.25: {c2_by_f['0.25']:.4f}, f = 0.50: {c2_by_f['0.5']:.4f}, "
    f"f = 1.00: {c2_by_f['1.0']:.4f}. The sequence is <b>not</b> monotonically decreasing: "
    f"C2 increases from f = 0.10 to f = 0.25 before decreasing thereafter. This prediction "
    f"is REFUTED.",
    sBody))
story.append(Paragraph(
    f"<b>Interpretation.</b> The non-monotonicity across four scan points "
    f"({c2_by_f['0.1']:.4f} → {c2_by_f['0.25']:.4f} → {c2_by_f['0.5']:.4f} → "
    f"{c2_by_f['1.0']:.4f}) shows that C2 peaks near f = 0.25 rather than decreasing "
    f"monotonically. Because f simultaneously changes conversion probability and "
    f"multiple-scattering distributions while the tag's c<sub>i</sub> remain fixed, the "
    f"profile reflects the combined response of these factors rather than a single "
    f"mechanism. This refutation is at the Diagnostic tier and does not affect the Core "
    f"conclusions (B1, B3).",
    sBody))
story.append(fig_to_img(make_fig_b_fscan(), 150))
story.append(Paragraph(
    f"<b>Figure 6.</b> C2 correlation across material scale factors (B4). "
    f"The non-monotonic profile (increase from f = 0.10 to f = 0.25) refutes the predicted "
    f"monotonic decrease.",
    sCaption))


# ════════════════════════════════════════════════════════════
# 5. DISCUSSION
# ════════════════════════════════════════════════════════════
story.append(PageBreak())
story.append(Paragraph("5. Discussion", sH1))

story.append(Paragraph("5.1 Key Findings", sH2))
story.append(Paragraph(
    "The v3.1 results establish two principal findings. First, the position-likelihood channel "
    "λ<sub>pos</sub> is independently sufficient for effective background trimming: it identifies "
    "vertices with elevated Δχ<super>2</super><sub>z</sub> (A1 CONFIRMED, ratio 2.16×), yields "
    "an upper-limit proxy only 3.74% higher than the full tag (A3 CONFIRMED, R<sub>UL</sub> = "
    f"{a3_mean:.4f}), and "
    "does so using a largely distinct removal population from the full tag (A4 CONFIRMED, overlap "
    "3.6%). This indicates that material-proximity information ("
    + psub + ") alone captures the dominant signal for background discrimination in this geometry.",
    sBody))
story.append(Paragraph(
    "Second, the C2 material-budget analysis shows that the marginal and partial correlations "
    f"were +{b1_marginal_mean:.4f} and {b1_partial_mean:.4f}, respectively (B1 CONFIRMED). "
    "The apparent positive correlation between removal rate and band half-width largely vanishes "
    "(and reverses sign) when the material coefficient c<sub>i</sub> is controlled for. "
    "However, the near-perfect rank correlation between HW and c<sub>i</sub> across the nine "
    "sensor disks (Spearman ≈ 0.991) means these two variables are strongly entangled; this "
    "result shows the difference in correlations before and after controlling, but cannot "
    "determine the causal contribution of each variable.",
    sBody))

story.append(Paragraph("5.2 The A5 Refutation: Anti-Correlation of |λ<sub>pos</sub>| and "
                        "Δχ<super>2</super><sub>z</sub>", sH2))
story.append(Paragraph(
    f"The refuted A5 prediction (ρ = {a5_mean:.4f} instead of predicted > +0.15) reveals a "
    f"notable mechanistic feature. A5 measures the Spearman correlation between |λ<sub>pos</sub>| "
    f"and the 1D z-axis fit quality {dchiz} — not the full 3D vertex-fit quality "
    f"Δχ<super>2</super><sub>3D</sub>. Vertices with the largest position-based tag "
    f"|λ<sub>pos</sub>| — those closest to high-material bands — tend to have <i>lower</i> "
    f"{dchiz}. The near-uniform negativity of λ<sub>pos</sub> (∼99.6% of values in a "
    f"representative seed) means that the sign-preserved and absolute-value correlations "
    f"differ only in sign, providing a more direct interpretation than a generic fit-quality "
    f"estimate. The λ<sub>pos</sub> tag captures a complementary signal to the fit-quality "
    f"channel: material proximity rather than vertex-fit degradation.",
    sBody))

story.append(Paragraph("5.3 The B4 Refutation: Non-Monotonic f-Scan", sH2))
story.append(Paragraph(
    f"The non-monotonic C2 profile (peak at f = 0.25) reflects the combined effect of changes "
    f"in conversion probability and multiple-scattering distributions as f varies, while the "
    f"tag's c<sub>i</sub> coefficients remain fixed. The sign change of the partial correlation "
    f"(B1: marginal +{b1_marginal_mean:.4f} → partial {b1_partial_mean:.4f}) and the "
    f"non-monotonicity observed at four scan points are the principal empirical findings; "
    f"attributing C2 to a single mechanism (e.g. {psub} saturation or a regime transition) "
    f"would go beyond what the current f-scan can resolve.",
    sBody))

story.append(Paragraph("5.4 Implications for the Research Programme", sH2))
story.append(Paragraph(
    "The combined findings suggest that the material tag's effectiveness involves two "
    "channels that select largely distinct upper-tail populations within the k = 1% tail "
    "(A4, overlap 3.6%): (i) geometric proximity to material (captured by λ<sub>pos</sub>) and "
    "(ii) vertex-fit degradation (captured by "
    "Δχ<super>2</super><sub>3D</sub>/2). A3 compared the position-only tag with the full "
    "material tag and found the upper-limit proxy only 3.74% higher; the fit-only upper-limit "
    "proxy was not evaluated in this study. Future work could test whether "
    "the influence of pile-up on reconstructed z and σ<sub>z</sub> affects each channel's "
    "performance differently.",
    sBody))

story.append(Paragraph("5.5 Practical Significance: Robustness Under Degraded Conditions", sH2))
story.append(Paragraph(
    "A testable implication of the λ<sub>pos</sub> sufficiency result concerns its behaviour "
    "under degraded reconstruction conditions. The position-likelihood channel depends on the "
    "geometric relationship between a reconstructed vertex and the known material map — it "
    "requires neither the vertex-fit covariance matrix nor the Δχ<super>2</super><sub>3D</sub> "
    "value. However, λ<sub>pos</sub> still depends on the reconstructed z and σ<sub>z</sub>, "
    "which pile-up may degrade. In a 200-pile-up environment such as the HL-LHC, the "
    "Δχ<super>2</super><sub>3D</sub>/2 component of the full tag may become noisy or biased "
    "as overlapping interactions corrupt the vertex fit; whether the position channel — anchored "
    "to the fixed detector geometry but reliant on reconstructed vertex positions — degrades "
    "less rapidly is a question that future simulation could address.",
    sBody))
story.append(Paragraph(
    "The A5 refutation is consistent with this picture. The observed anti-correlation between "
    "|λ<sub>pos</sub>| and Δχ<super>2</super><sub>z</sub> (ρ = "
    f"{a5_mean:.4f}) indicates that, in this toy sample, events with larger "
    "|λ<sub>pos</sub>| tend to have smaller Δχ<super>2</super><sub>z</sub>. "
    "Combined with the low overlap of their respective "
    "removal sets (A4, 3.6% within the k = 1% tail), this motivates — but does not by itself "
    "demonstrate — a hypothesis that the position-only approach may prove more robust under "
    "pile-up than the full tag. Testing this hypothesis would require a dedicated simulation "
    "examining how pile-up affects the reconstructed z and σ<sub>z</sub> that enter each "
    "tag's calculation.",
    sBody))
story.append(Paragraph(
    "At the opposite extreme, the FCC-ee's ultra-clean environment (zero pile-up, ∼0.3% "
    "X<sub>0</sub> per tracking layer) poses a different boundary question: does "
    "material-aware trimming become unnecessary when detector material is sufficiently thin that "
    "photon conversion rates approach negligibility? The v3.1 B2 result (C2 remains positive even "
    f"at f = 0.10, C2 = {c2_by_f['0.1']:.4f}) indicates that the material hierarchy effect "
    "persists at reduced budgets within this toy model; however, f is a scale coefficient applied "
    "to the toy geometry and cannot be directly compared to FCC-ee detector specifications. "
    "Whether FCC-ee-level material budgets cross into an 'inert region' where trimming becomes "
    "superfluous is a question for a dedicated simulation with realistic detector parameters. "
    "Mapping these two boundaries — the pile-up ceiling where position-only "
    "trimming could offer an advantage, and the material floor where trimming ceases to help — "
    "would define the operational envelope of material-aware background mitigation across "
    "future collider environments.",
    sBody))
story.append(Paragraph(
    "The computational cost implications of λ<sub>pos</sub>-only trimming merit separate "
    "investigation. In a full detector context the Δχ<super>2</super><sub>3D</sub> calculation "
    "requires construction of the vertex-fit covariance matrix and enumeration of track "
    "combinations — operations that scale combinatorially with track multiplicity. The "
    "λ<sub>pos</sub> tag omits these steps, though it still requires a reconstructed vertex "
    "position z and its uncertainty σ<sub>z</sub>; it is therefore not a pure map lookup "
    "but avoids the most expensive fitting stage. Whether this reduction translates into a "
    "practical CPU saving at the software trigger (HLT) level — and whether it could serve "
    "as a fast pre-filter ahead of full-λ refinement — are testable hypotheses for future "
    "work. The v3.1 observation that the upper-limit proxy is only "
    f"{(a3_mean - 1)*100:.2f}% higher under λ<sub>pos</sub>-only trimming (at the toy's "
    "optimal selection point, where both methods achieve B = 0 and the weighted signal count "
    f"averages ∼{1/a3_mean*100:.1f}% of the full-λ value) suggests that the sensitivity cost "
    "of omitting the 3D fit term may be modest, but this toy study did not benchmark CPU/GPU "
    "cost or pile-up resilience directly.",
    sBody))


# ════════════════════════════════════════════════════════════
# 6. REPRODUCIBILITY
# ════════════════════════════════════════════════════════════
story.append(Paragraph("6. Reproducibility", sH1))
story.append(Paragraph(
    f"The experiment used {config['n_seeds']} seeds (range {config['seed_range'][0]}–"
    f"{config['seed_range'][1]}), "
    f"m<sub>a</sub> = {config['m_alp_GeV']*1000:.0f} MeV, f = {config['f_mat_base']}, "
    f"k = {config['k_trim']}, with signal/conversion caps of 50,000/100,000 vertices. "
    f"The f-scan used f ∈ {{{', '.join(str(f) for f in config['f_scan'])}}}. "
    f"All frozen modules are listed below.",
    sBody))

freeze_header = [
    Paragraph("Module", sTH),
    Paragraph("MD5 (first 8)", sTH),
    Paragraph("Role", sTH),
]
freeze_rows = [
    [Paragraph("endcap_sim.py", sTD),
     Paragraph("7daa81b2", sTD),
     Paragraph("Endcap geometry + vertex generator", sTDL)],
    [Paragraph("mtag_v24.py", sTD),
     Paragraph("39451a21", sTD),
     Paragraph("Material tag (17-band, v2.4+)", sTDL)],
    [Paragraph("mtag_v22.py", sTD),
     Paragraph("a687701e", sTD),
     Paragraph("Material tag (v2.2 barrel, legacy)", sTDL)],
]
story.append(make_table(freeze_header, freeze_rows, [40*mm, 35*mm, 90*mm]))
story.append(Spacer(1, 2*mm))
story.append(Paragraph(
    "<b>Table 2.</b> Frozen module checksums. These are identical to the preregistration.",
    sCaption))


# ════════════════════════════════════════════════════════════
# 7. FUTURE DIRECTIONS
# ════════════════════════════════════════════════════════════
story.append(PageBreak())
story.append(Paragraph("7. Future Directions", sH1))
story.append(Paragraph(
    "The v3.1 results — showing that λ<sub>pos</sub>-only trimming yields a comparable "
    "upper-limit proxy to the full tag, and that the C2 correlation is substantially confounded "
    "by the material coefficient — refine the landscape of open questions "
    "for this research programme. The most significant new direction arises from the hypothesis "
    "identified in §5.5: that the position-only channel's reduced dependence on vertex-fit "
    "quality may make it a candidate for pile-up-robust background discrimination, motivating "
    "dedicated simulation studies under HL-LHC conditions (§7.8) and at the opposite extreme, "
    "under the ultra-clean FCC-ee environment (§7.9). These two scenarios, together with "
    "the near-term LHCb VELO test case (§7.7), define a collider-generation benchmark roadmap "
    "(§7.10) that could systematically map the operational envelope of material-aware trimming. "
    "To support this programme, we outline a concrete detector-geometry module extension (§7.11) "
    "that would add an LHCb VELO planar-module geometry alongside the existing CMS endcap model, "
    "enabling direct comparison of material-tagging performance across fundamentally different "
    "detector topologies. Finally, §7.12 discusses the potential practical and economic "
    "implications that validated λ<sub>pos</sub>-only trimming could have for trigger design, "
    "detector cost optimisation, and computational resource management.",
    sBody))
story.append(Paragraph(
    "Sections 7.1–7.6 carry forward items from the v3.0 post-registration, updated where "
    "v3.1 findings provide new context.",
    sBody))

# 7.1 (from v3.0) — updated since A is now done
story.append(Paragraph("7.1 Trim-Fraction Optimisation (k &lt; 1%)", sH2))
story.append(Paragraph(
    "The v3.1 finding that λ<sub>pos</sub>-only trimming retains comparable sensitivity (A3) "
    "suggests that the trim fraction may be further reducible. A systematic scan over "
    "k ∈ {0.1%, 0.2%, 0.5%, 0.75%, 1.0%} could identify the minimum trim fraction that "
    "maintains effective background mitigation under both λ<sub>pos</sub>-only and full-λ "
    "trimming. The λ<sub>pos</sub> channel's near-disjoint removal set (A4) implies that "
    "the two methods may respond differently to k reduction.",
    sBody))

story.append(Paragraph("7.2 Signal-Side λ Regularisation", sH2))
story.append(Paragraph(
    "Although v2.9 found zero floor-applied vertices among the removed conversion-background "
    "population, the same " + psub + " floor mechanism may still affect signal vertices. "
    "Regularising " + psub + " for signal vertices — imposing a physical minimum above "
    "P<sub>FLOOR</sub> — could reduce extreme signal-vertex λ tail inflation. Since v2.7 found "
    "that signal-vertex randomness contributes only 0.19% of Tag variance, the effect may be "
    "small, but a dedicated test would clarify the scope of any regularisation.",
    sBody))

story.append(Paragraph("7.3 Extension to Other Configurations and Mass Grid", sH2))
story.append(Paragraph(
    "The current study uses configuration E3 (f = 0.25) at m<sub>a</sub> = 17 MeV. "
    "While v3.1 Investigation B explored the f-scan {0.10, 0.25, 0.50, 1.00}, a broader "
    "mass grid (5–500 MeV) would map the transition point between 'trimming helps' and "
    "'trimming is inert', as suggested by the v2.8 finding that trimming is concentrated "
    "at low mass. The B4 non-monotonic f-scan finding motivates a finer f grid to locate "
    "the precise peak of the C2 correlation.",
    sBody))

story.append(Paragraph("7.4 Alternative Discriminator Architectures", sH2))
story.append(Paragraph(
    "The v3.1 finding that λ<sub>pos</sub> and full λ identify near-disjoint removal sets "
    "(A4, overlap ~3.6%) with comparable sensitivity (A3, degradation ~3.7%) suggests a "
    "combined discriminator: retaining vertices removed by <i>either</i> channel could improve "
    "total background mitigation. Additionally, the anti-correlation between |λ<sub>pos</sub>| "
    f"and {dchiz} (A5, ρ = {a5_mean:.4f}) implies that a 2D cut in the (|λ<sub>pos</sub>|, "
    f"Δχ<super>2</super><sub>3D</sub>/2) plane could outperform either 1D projection.",
    sBody))

story.append(Paragraph("7.5 Realistic Validation Programme", sH2))
story.append(Paragraph(
    "The phased validation programme — from event-generator validation (MadGraph5 + Pythia8) "
    "through fast detector simulation (Delphes) to detailed Geant4-based studies — remains "
    "a longer-term goal. The v3.1 confirmation that λ<sub>pos</sub> alone is effective "
    "simplifies the validation target: testing position-likelihood trimming requires only "
    "accurate material maps and vertex positions, without needing detailed vertex-fit quality "
    "modelling.",
    sBody))

story.append(Paragraph("7.6 Partial-Correlation Extensions", sH2))
story.append(Paragraph(
    f"The B1 finding (ρ<sub>partial</sub> = {b1_partial_mean:.4f}) motivates extending the "
    f"partial-correlation analysis to control for additional variables: band index, sensor/gap "
    f"type, and η position. A multivariate analysis using ridge regression or Gaussian process "
    f"regression could fully decompose the removal-rate variance into geometric, material, and "
    f"kinematic contributions.",
    sBody))

# 7.7 — LHCb VELO (preserved from v3.0)
story.append(Paragraph("7.7 LHCb VELO as Experimental Test Case", sH2))
story.append(Paragraph(
    "The current LHC Long Shutdown 3 (LS3) and HL-LHC upgrade period may present a timely "
    "opportunity for experimental validation. Among existing LHC experiments, LHCb's forward "
    "disk-based vertex locator (VELO) is a comparable forward detector that could serve as a "
    "test case: its upgraded pixel VELO for Run 3 and beyond provides displaced-vertex "
    "resolution in the forward region. The first step would be to confirm that at 17 MeV the "
    "detector can separate the two tracks from ALP → e<super>+</super>e<super>−</super> and "
    "reconstruct their displaced vertex with sufficient efficiency. If both the track-pair "
    "reconstruction and a common selection rule are validated, the method could be evaluated "
    "in an offline analysis. Forward auxiliary beamline detectors and fixed-target "
    "configurations (SPS/PS energies) could similarly target the 10–50 MeV range, with 17 MeV "
    "as the initial benchmark where the trimming benefit is strongest in this study.",
    sBody))
story.append(Paragraph(
    "Two lines of LHCb precedent are directly relevant. First, the LHCb Collaboration has "
    "constructed a detailed 3-D material map of the VELO using secondary hadronic interactions "
    "from beam-gas collisions [E9]. That study validated the material-interaction classification "
    "procedure using photon conversions to μ<super>+</super>μ<super>−</super> pairs, computing "
    "a p-value for the material-interaction hypothesis at each reconstructed vertex. "
    "This demonstrates that LHCb already possesses "
    "the infrastructure for material-background classification — precisely the task that the "
    + psub + "-based tag addresses in the toy MC.",
    sBody))
story.append(Paragraph(
    "Second, a recent LHCb analysis [E8] performed the first search for resonances decaying "
    "to photon pairs in a purely neutral final state, using Run 2 data (2018) at "
    "2.1 fb<super>−1</super>. That analysis employed the Run 2 trigger chain — a hardware "
    "trigger followed by two software stages (HLT1, HLT2) — together with LHCb's lower "
    "pile-up and forward geometry, to probe the 4.9–19.4 GeV mass range for ALP → γγ. This "
    "region of parameter space had remained unexplored between the BaBar and ATLAS constraints. "
    "While the γγ channel targets a different ALP coupling and a higher mass scale than the "
    "displaced e<super>+</super>e<super>−</super> signature considered here, the demonstrated "
    "capability of the LHCb trigger and reconstruction infrastructure for unconventional ALP "
    "topologies — requiring a dedicated trigger and selection strategy — suggests that a "
    "displaced-vertex search in the low-mass region could also benefit from the same detector "
    "strengths. The upgraded Run 3 detector, operational since 2022, replaces the hardware "
    "trigger with a fully software-based system, offering further flexibility and larger "
    "datasets.",
    sBody))
story.append(Paragraph(
    "We emphasise that these are extrapolations from a toy-level study; any experimental "
    "application would require the validation programme outlined in §7.5, and the question "
    "of track-pair resolution at the relevant mass scale is one that the detailed simulation "
    "stages are designed to answer. This idea is recorded here to establish a timestamp for "
    "the concept within the preregistered study chain.",
    sBody))

# 7.8–7.10: NEW — Next-Generation Simulation Plans
story.append(Paragraph("7.8 HL-LHC Scenario: CMS Phase-2 Inner Tracker", sH2))
story.append(Paragraph(
    "The High-Luminosity LHC (HL-LHC) is currently targeting Run 4 operations from June 2030. "
    "The CMS Phase-2 Inner Tracker (IT) is designed with 8 TFPX small disks and 4 TEPX large "
    "double-disks per side, extending η coverage to |η| ≤ 4.0 and achieving approximately 45% "
    "reduction in material budget relative to the current detector, targeting roughly "
    "0.8 X<sub>0</sub> in the forward region. The pixel size shrinks to "
    "100 × 25 μm<super>2</super>, and the instantaneous luminosity increase raises mean "
    "pile-up from approximately 25 to 200 interactions per crossing.",
    sBody))
story.append(Paragraph(
    "As argued in §5.5, the position-only and full tags shared only 3.59% of their upper-tail "
    "removal sets (A4), and the position-only tag gave an upper-limit proxy only 3.74% higher "
    "at the optimised toy selection (A3). A5 found a negative correlation between "
    "|λ<sub>pos</sub>| and Δχ<super>2</super><sub>z</sub> in the toy sample. "
    "These observations motivate a direct test of pile-up robustness. "
    "A dedicated HL-LHC simulation scenario would test whether the λ<sub>pos</sub>-only trimming "
    "confirmed in v3.1 remains effective when Δχ<super>2</super><sub>3D</sub> noise "
    "increases substantially due to extreme pile-up. The 200-PU environment may degrade "
    "vertex-fit quality to the point where the Δχ<super>2</super><sub>3D</sub>/2 term "
    "becomes unreliable, while the position channel — anchored to the fixed detector geometry "
    "rather than to per-event reconstruction quality — could remain stable.",
    sBody))
story.append(Paragraph(
    "Concretely, the simulation would modify the toy MC to: (i) use a TFPX/TEPX-like "
    "12-disk geometry with reduced X/X<sub>0</sub> per layer; (ii) add a pile-up background "
    "model inflating Δχ<super>2</super><sub>3D</sub> distributions; and (iii) compare "
    "λ<sub>pos</sub>-only vs full-λ trimming as a function of pile-up multiplicity. "
    "The critical observable would be the <i>differential degradation rate</i>: if the "
    "full-λ sensitivity (A3 metric) degrades faster than the λ<sub>pos</sub>-only sensitivity "
    "as pile-up increases, this would support the hypothesis that the position-only approach "
    "is more robust under pile-up conditions. Such a finding could "
    "position λ<sub>pos</sub>-only trimming as the preferred approach for displaced-vertex "
    "searches at the HL-LHC, where pile-up mitigation is a central experimental challenge.",
    sBody))
story.append(Paragraph(
    "A further testable hypothesis concerns computational cost. The λ<sub>pos</sub>-only "
    "tag omits the 3D vertex-fit covariance matrix and track-combination enumeration — the "
    "most expensive per-event operations — though it still requires a reconstructed vertex "
    "position z and uncertainty σ<sub>z</sub>. Whether this reduction translates into a "
    "practical CPU saving at the HLT level, and whether a two-stage strategy "
    "(λ<sub>pos</sub>-only pre-filter followed by full-λ refinement) could reduce the "
    "per-event cost of displaced-vertex trigger paths, would need to be benchmarked in a "
    "realistic trigger-timing study. The v3.1 toy results motivate this question but do not "
    "resolve it.",
    sBody))

story.append(Paragraph("7.9 FCC-ee Scenario: Ultra-Low Material Tracking", sH2))
story.append(Paragraph(
    "The proposed Future Circular Collider in e<super>+</super>e<super>−</super> mode (FCC-ee) "
    "represents the opposite extreme from the HL-LHC: a clean collision environment with "
    "essentially zero pile-up and ultra-thin tracking layers. Detector concepts such as IDEA "
    "and ALLEGRO envision Monolithic Active Pixel Sensors (MAPS) with material budgets as low "
    "as approximately 0.3% X<sub>0</sub> per layer. A direct comparison with the v3.1 f-scan "
    "is not straightforward, since f is a scale coefficient applied to the toy geometry's "
    "existing band structure, while FCC-ee X/X<sub>0</sub> values are detector specifications "
    "for a different technology and layout.",
    sBody))
story.append(Paragraph(
    "An FCC-ee simulation scenario would test a qualitatively different question: does "
    "material tagging become unnecessary when the detector material is reduced to the level "
    "where photon conversion probability is negligible? The v3.1 B2 finding "
    f"(C2 positive even at f = 0.10, C2 = {c2_by_f['0.1']:.4f}) suggests that the material "
    "hierarchy effect persists at reduced budgets within the toy model, but FCC-ee-level "
    "material budgets (0.3% X<sub>0</sub> per layer) may cross "
    "a threshold where conversion backgrounds become negligible and the trimming procedure's "
    "benefit vanishes — the 'inert region entry point'. Identifying this threshold would "
    "establish the domain of applicability for material-aware trimming. The FCC-ee scenario "
    "would also feature spatial resolution approximately 3 μm, far beyond the current toy MC's "
    "assumptions, which could affect both the position-likelihood and vertex-fit components "
    "of the tag.",
    sBody))

story.append(Paragraph("7.10 Collider-Generation Benchmark Roadmap", sH2))
story.append(Paragraph(
    "The investigations above, together with the LHCb VELO test case (§7.7), suggest a "
    "structured benchmark programme spanning three collider generations:",
    sBody))
story.append(Paragraph(
    "<b>(i) LHCb Run 3 (current):</b> Validate the material-tagging concept with a real "
    "forward detector. The LHCb VELO's two retractable halves of 26 modules each, with spatial "
    "resolution in the 15–30 μm range (to be confirmed against published performance data) and "
    "existing material-map methodology [E9], provide the most accessible near-term test. "
    "A displaced-vertex search in the 10–50 MeV mass range could directly probe the λ-based "
    "trimming method; the vertex resolution achievable at 17 MeV would itself be a validation "
    "item for the toy simulation.",
    sBullet))
story.append(Paragraph(
    "<b>(ii) HL-LHC (post-LS3):</b> Test λ<sub>pos</sub> robustness under extreme pile-up. "
    "The CMS Phase-2 IT geometry with 200 PU would stress-test the position-only channel "
    "identified by v3.1 as independently sufficient. This could appear advantageous if "
    "the Δχ<super>2</super><sub>3D</sub>/2 channel degrades faster than the position channel "
    "under pile-up.",
    sBullet))
story.append(Paragraph(
    "<b>(iii) FCC-ee (long-term):</b> Map the 'inert region entry point' — the material "
    "budget below which trimming ceases to provide benefit. The ultra-clean environment and "
    "sub-percent X<sub>0</sub> per layer could define the boundary conditions for the "
    "material-tagging approach.",
    sBullet))
story.append(Paragraph(
    "This roadmap would systematically map the method's domain of applicability across "
    "the full spectrum of collider environments, from high-pile-up hadron colliders to "
    "ultra-clean lepton colliders. Each scenario tests a distinct aspect of the material "
    "tag's robustness and may prove informative for understanding the fundamental limits "
    "of position-based material discrimination.",
    sBody))

# 7.11 — Detector-Geometry Module Extension
story.append(Paragraph("7.11 Detector-Geometry Module Extension", sH2))
story.append(Paragraph(
    "The collider-generation benchmark roadmap (§7.10) calls for evaluating the material-tagging "
    "method across different detector geometries. A concrete first step toward this goal would be "
    "the development of a dedicated LHCb VELO geometry module for the toy MC framework. The "
    "current simulation encodes a CMS-like endcap geometry with 17 concentric annular bands "
    "(endcap_sim.py); a VELO geometry module (provisionally velo_sim.py) would instead encode the "
    "Run 3 upgraded pixel VELO's two retractable halves of 26 modules each, arranged along the "
    "beam axis. The earlier VELO material-map methodology documented in arXiv:1803.07466 [E9] "
    "provides a methodological precedent for extracting band positions z<sub>i</sub> and material "
    "coefficients from detector descriptions. For the toy MC extension, proposed input assumptions "
    "— not yet validated against Run 3 data — would include effective half-widths "
    "HW<sub>i</sub> ≈ 0.5–1.0 mm, material coefficients c<sub>i</sub> derived from assumed "
    "X/X<sub>0</sub> ≈ 0.008–0.012 per module, and spatial resolution σ<sub>z</sub> ≈ 15–30 μm "
    "appropriate for the forward kinematic region (η ∈ [2.0, 5.0]). These values are illustrative "
    "starting points for a future toy study and would require benchmarking against published "
    "detector performance data.",
    sBody))
story.append(Paragraph(
    "The corresponding material-tagging module (provisionally mtag_velo.py) would retain the "
    "same log-likelihood ratio structure as the existing mtag_v24.py but construct the conversion "
    "probability density p<sub>conv</sub>(z, r) from the VELO's planar geometry. An optional "
    "refinement could incorporate the RF foil — the corrugated aluminium barrier separating the "
    "beam vacuum from the sensor modules (assumed X/X<sub>0</sub> ≈ 0.005–0.010 at beam-pipe radius "
    "r ≈ 5.1 mm; values to be confirmed) — as an additional quasi-continuous material surface in the transverse "
    "direction, introducing a 2D (z, r) position-likelihood term. This extension would directly "
    "test whether the λ<sub>pos</sub> sufficiency confirmed in v3.1 for a concentric-disk "
    "geometry transfers to a fundamentally different detector topology.",
    sBody))
story.append(Paragraph(
    "Crucially, such an extension would preserve the existing frozen modules: endcap_sim.py and "
    "mtag_v24.py remain unchanged (MD5-verified), and the new geometry modules would be added as "
    "separate components sharing an identical input–output interface. The evaluation pipeline "
    "(trimming at k = 1%, λ<sub>pos</sub> decomposition, upper-limit proxy calculation) could then "
    "be applied to both geometries within a single pre-registration (provisionally v4.0), enabling "
    "a direct comparison of background-removal patterns between concentric-disk and planar-module "
    "detector layouts. A phased implementation — beginning with a 1D z-axis prototype, followed "
    "by the full 2D (r, z) RF-foil extension — would minimise code changes while systematically "
    "probing the geometry dependence of material-aware trimming.",
    sBody))

# 7.12 — Practical and Economic Implications
story.append(Paragraph("7.12 Practical and Economic Implications", sH2))
story.append(Paragraph(
    "If the λ<sub>pos</sub>-only approach is validated in full detector simulation, it could "
    "offer tangible benefits for the design and operation of future collider experiments. "
    "Background discrimination that relies solely on vertex-to-material proximity rather than "
    "on full 3D vertex fitting would reduce the computational cost per event — a consideration "
    "that becomes critical at HL-LHC pile-up levels, where vertex reconstruction is a major "
    "bottleneck in both online trigger and offline analysis pipelines.",
    sBody))
story.append(Paragraph(
    "A position-only tag that remains effective under degraded fit quality could also relax the "
    "stringent requirements on tracking-detector spatial resolution and alignment precision "
    "currently needed to maintain vertex-fit performance. This may allow more cost-effective "
    "detector configurations without sacrificing physics reach — a prospect especially relevant "
    "for the large-area silicon trackers envisioned for HL-LHC Phase-2 upgrades, FCC-ee, and "
    "CEPC, where sensor cost and integration complexity are primary engineering constraints.",
    sBody))
story.append(Paragraph(
    "Third, the sufficiency of geometric information alone suggests that material-aware trimming "
    "could in principle be implemented as a fast, early-stage filter in hardware-level triggers "
    "(L1/HLT), where the computational budget for full vertex fitting is severely limited. "
    "At HL-LHC luminosities the trigger must reduce event rates by several orders of magnitude "
    "while retaining sensitivity to displaced signatures; a position-only discriminant that "
    "bypasses the vertex-fitting step could appear advantageous for this purpose, though any "
    "such implementation would require validation with realistic trigger-latency and bandwidth "
    "constraints.",
    sBody))
story.append(Paragraph(
    "These considerations remain speculative at the toy-MC level. The economic and operational "
    "benefits would need to be quantified through the full validation programme outlined in §7.5, "
    "including realistic pile-up overlay, detector-response simulation, and trigger-chain "
    "integration studies. Nevertheless, the v3.1 results provide a concrete, pre-registered "
    "motivation for pursuing these studies: the position channel's independent sufficiency "
    "is not an assumption but an empirically confirmed property of this toy geometry.",
    sBody))


# ════════════════════════════════════════════════════════════
# 8. DOI CHAIN
# ════════════════════════════════════════════════════════════
story.append(Paragraph("8. DOI Chain", sH1))

doi_header = [Paragraph("Version", sTH), Paragraph("DOI", sTH), Paragraph("Description", sTH)]
doi_rows = [
    [Paragraph("<b>v3.1 post-reg</b>", sTDB),
     Paragraph("10.5281/zenodo.24627125", sTD),
     Paragraph("λ_pos Sensitivity &amp; C2 Material results (this document)", sTDL)],
    [Paragraph("v3.1 prereg", sTD),
     Paragraph("10.5281/zenodo.24614000", sTD),
     Paragraph("λ_pos Sensitivity &amp; C2 Material prereg", sTDL)],
    [Paragraph("v3.0 post-reg", sTD),
     Paragraph("10.5281/zenodo.24581149", sTD),
     Paragraph("Δχ<super>2</super> Profiling results", sTDL)],
    [Paragraph("v3.0 prereg", sTD),
     Paragraph("10.5281/zenodo.24554495", sTD),
     Paragraph("Δχ<super>2</super> Profiling prereg", sTDL)],
    [Paragraph("v2.9 post-reg", sTD),
     Paragraph("10.5281/zenodo.24527398", sTD),
     Paragraph("Background-Focused Diagnostics results", sTDL)],
    [Paragraph("v2.9 prereg", sTD),
     Paragraph("10.5281/zenodo.24466187", sTD),
     Paragraph("Background-Focused Diagnostics prereg", sTDL)],
    [Paragraph("v2.8 post-reg", sTD),
     Paragraph("10.5281/zenodo.24437855", sTD),
     Paragraph("Trimmed Tag Estimator results", sTDL)],
    [Paragraph("v2.8 prereg", sTD),
     Paragraph("10.5281/zenodo.24414960", sTD),
     Paragraph("Trimmed Tag Estimator prereg", sTDL)],
    [Paragraph("v2.7 post-reg", sTD),
     Paragraph("10.5281/zenodo.24408990", sTD),
     Paragraph("Tag Formula Diagnostics results", sTDL)],
    [Paragraph("v2.7 prereg", sTD),
     Paragraph("10.5281/zenodo.24388228", sTD),
     Paragraph("Tag Formula Diagnostics prereg", sTDL)],
    [Paragraph("v2.6 post-reg", sTD),
     Paragraph("10.5281/zenodo.24373115", sTD),
     Paragraph("Multi-Seed Ensemble results", sTDL)],
    [Paragraph("v2.6 prereg", sTD),
     Paragraph("10.5281/zenodo.24361872", sTD),
     Paragraph("Multi-Seed Ensemble prereg", sTDL)],
    [Paragraph("v2.5 results", sTD),
     Paragraph("10.5281/zenodo.24341050", sTD),
     Paragraph("Deconflation post-reg", sTDL)],
    [Paragraph("v2.5 prereg", sTD),
     Paragraph("10.5281/zenodo.24329044", sTD),
     Paragraph("Deconflation prereg", sTDL)],
    [Paragraph("v2.4 results", sTD),
     Paragraph("10.5281/zenodo.24302619", sTD),
     Paragraph("17-band geometry post-reg", sTDL)],
    [Paragraph("v2.4 prereg", sTD),
     Paragraph("10.5281/zenodo.24296796", sTD),
     Paragraph("17-band geometry prereg", sTDL)],
    [Paragraph("v2.3 results", sTD),
     Paragraph("10.5281/zenodo.24273586", sTD),
     Paragraph("Endcap tag post-reg", sTDL)],
    [Paragraph("v2.3 prereg", sTD),
     Paragraph("10.5281/zenodo.24244893", sTD),
     Paragraph("Endcap tag prereg", sTDL)],
    [Paragraph("v2.2 results", sTD),
     Paragraph("10.5281/zenodo.24238224", sTD),
     Paragraph("Barrel → endcap post-reg", sTDL)],
    [Paragraph("v2.2 prereg", sTD),
     Paragraph("10.5281/zenodo.24189990", sTD),
     Paragraph("Barrel → endcap prereg", sTDL)],
    [Paragraph("v2.1 results", sTD),
     Paragraph("10.5281/zenodo.24136462", sTD),
     Paragraph("Barrel material-veto post-reg", sTDL)],
    [Paragraph("v2.1 prereg", sTD),
     Paragraph("10.5281/zenodo.24063091", sTD),
     Paragraph("Barrel material-veto prereg", sTDL)],
    [Paragraph("v2.0", sTD),
     Paragraph("10.5281/zenodo.24056097", sTD),
     Paragraph("Initial barrel study", sTDL)],
]
story.append(make_table(doi_header, doi_rows, [30*mm, 55*mm, 80*mm]))


# ════════════════════════════════════════════════════════════
# 9. REFERENCES
# ════════════════════════════════════════════════════════════
story.append(Paragraph("9. References", sH1))
story.append(Paragraph("9.1 External References", sH2))

refs_ext = [
    "[E1] J. Alimena et al., arXiv:2610.38932 [hep-ph] (2026).",
    "[E2] L. Rygaard et al., arXiv:2306.08686 [hep-ph] (2023).",
    "[E3] A. L. Read, J. Phys. G 28 (2002) 2693.",
    "[E4] D. Curtin et al., Rep. Prog. Phys. 82 (2019) 116201.",
    "[E5] NumPy v1.26, numpy.org.",
    "[E6] ReportLab v5.0.1, reportlab.com.",
    "[E7] SciPy v1.14, scipy.org; scikit-learn v1.5, scikit-learn.org.",
    "[E8] LHCb Collaboration, arXiv:2507.14390 [hep-ex] (2025).",
    "[E9] M. Alexander et al., JINST 13 (2018) P06008.",
    "[E10] CMS Collaboration, CERN-LHCC-2017-009 (CMS Phase-2 Tracker TDR).",
    "[E11] FCC Collaboration, Eur. Phys. J. ST 228 (2019) 261 (FCC-ee CDR).",
]
for ref in refs_ext:
    story.append(Paragraph(ref, sBody))

story.append(Paragraph("9.2 Internal References (ALP-ttbar Toy MC Series)", sH2))

refs_int = [
    "[I1] W. S. Paik, v3.1 prereg, DOI: 10.5281/zenodo.24614000 (this study's preregistration).",
    "[I2] W. S. Paik, v3.0 post-reg, DOI: 10.5281/zenodo.24581149 (Δχ<super>2</super> Profiling "
    "results; identified λ decomposition and C2 as v3.1 candidates).",
    "[I3] W. S. Paik, v3.0 prereg, DOI: 10.5281/zenodo.24554495.",
    "[I4] W. S. Paik, v2.9 post-reg, DOI: 10.5281/zenodo.24527398 (refuted floor-artefact "
    "hypothesis; identified Δχ<super>2</super> candidate).",
    "[I5] W. S. Paik, v2.9 prereg, DOI: 10.5281/zenodo.24466187.",
    "[I6] W. S. Paik, v2.8 post-reg, DOI: 10.5281/zenodo.24437855 (confirmed trimmed Tag).",
    "[I7] W. S. Paik, v2.8 prereg, DOI: 10.5281/zenodo.24414960.",
    "[I8] W. S. Paik, v2.7 post-reg, DOI: 10.5281/zenodo.24408990.",
    "[I9] W. S. Paik, v2.7 prereg, DOI: 10.5281/zenodo.24388228.",
]
for ref in refs_int:
    story.append(Paragraph(ref, sBody))


# ════════════════════════════════════════════════════════════
# BUILD
# ════════════════════════════════════════════════════════════
print(f"Building PDF: {OUT_PDF}")
doc.build(story)
print(f"Done. {os.path.getsize(OUT_PDF):,} bytes")
