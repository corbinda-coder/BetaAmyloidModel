"""Build the final presentation for amyloid model v2: Amyloid_Model_v2.pptx

Uses the figures already produced by the v2 scripts (run them first if any PNG is
missing). Requires python-pptx.  Usage: python make_slides_v2.py
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get('SLIDES_OUT', os.path.join(HERE, 'Amyloid_Model_v2.pptx'))

NAVY = RGBColor(0x14, 0x21, 0x3D)
GOLD = RGBColor(0xE9, 0xA2, 0x3B)
INK = RGBColor(0x1F, 0x29, 0x37)
MUTED = RGBColor(0x5B, 0x64, 0x72)
TINT = RGBColor(0xEE, 0xF2, 0xF7)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
ICE = RGBColor(0xC9, 0xD6, 0xEA)
BLUE = RGBColor(0x2A, 0x78, 0xD6)
ORANGE = RGBColor(0xEB, 0x68, 0x34)
AQUA = RGBColor(0x1B, 0xAF, 0x7A)
HEAD, BODY = 'Cambria', 'Calibri'

prs = Presentation()
prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
BLANK = prs.slide_layouts[6]
W = 13.333


def fig(name):
    p = os.path.join(HERE, name)
    if not os.path.exists(p):
        raise SystemExit(f'missing figure {name}: run the v2 scripts first')
    return p


def bg(slide, color):
    f = slide.background.fill
    f.solid()
    f.fore_color.rgb = color


def text(slide, x, y, w, h, paras, size=16, color=INK, font=BODY, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, margin=0.05, space_after=6, name=None):
    """paras: str | list of str | list of list-of-runs; a run is str or (str, dict)."""
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        tb.name = name
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    for side in ('left', 'right', 'top', 'bottom'):
        setattr(tf, f'margin_{side}', Inches(margin))
    if isinstance(paras, str):
        paras = [paras]
    for i, para in enumerate(paras):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        runs = para if isinstance(para, list) else [para]
        for r in runs:
            t, o = (r, {}) if isinstance(r, str) else r
            run = p.add_run()
            run.text = t
            f = run.font
            f.name = o.get('font', font)
            f.size = Pt(o.get('size', size))
            f.bold = o.get('bold', bold)
            f.italic = o.get('italic', False)
            f.color.rgb = o.get('color', color)
    return tb


def bullets(slide, x, y, w, h, items, size=15, color=INK, space_after=8):
    tb = text(slide, x, y, w, h, [''], size=size, color=color)
    tf = tb.text_frame
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        runs = item if isinstance(item, list) else [item]
        for r in runs:
            t, o = (r, {}) if isinstance(r, str) else r
            run = p.add_run()
            run.text = t
            run.font.name = BODY
            run.font.size = Pt(o.get('size', size))
            run.font.bold = o.get('bold', False)
            run.font.color.rgb = o.get('color', color)
        pPr = p._p.get_or_add_pPr()
        pPr.set('marL', str(Emu(Inches(0.25))))
        pPr.set('indent', str(-Emu(Inches(0.25))))
        from pptx.oxml.ns import qn
        for tag in ('a:buNone', 'a:buChar', 'a:buAutoNum'):
            for el in pPr.findall(qn(tag)):
                pPr.remove(el)
        bu = pPr.makeelement(qn('a:buChar'), {'char': '•'})
        pPr.append(bu)
    return tb


def box(slide, x, y, w, h, fill, shape=MSO_SHAPE.ROUNDED_RECTANGLE, line=None, name=None):
    s = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if name:
        s.name = name
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line is None:
        s.line.fill.background()
    else:
        s.line.color.rgb = line
    s.shadow.inherit = False
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        s.adjustments[0] = 0.08
    return s


def badge(slide, x, y, label, d=0.52, fill=GOLD, color=NAVY, size=18):
    c = box(slide, x, y, d, d, fill, shape=MSO_SHAPE.OVAL, name=f'badge {label}')
    tf = c.text_frame
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    r.font.name, r.font.size, r.font.bold, r.font.color.rgb = HEAD, Pt(size), True, color
    return c


def picture(slide, name, x, y, w=None, h=None):
    path = fig(name)
    iw, ih = Image.open(path).size
    if w is not None and h is not None:          # fit inside box, keep aspect, top-left aligned
        s = min(w / iw, h / ih)
        w, h = iw * s, ih * s
    elif w is not None:
        h = w * ih / iw
    else:
        w = h * iw / ih
    pic = slide.shapes.add_picture(path, Inches(x), Inches(y), Inches(w), Inches(h))
    pic.name = name
    return pic, w, h


N_SLIDES = [0]


def content_slide(title, step=None, notes=''):
    s = prs.slides.add_slide(BLANK)
    bg(s, WHITE)
    N_SLIDES[0] += 1
    tx = 0.6
    if step:
        badge(s, 0.6, 0.5, step)
        tx = 1.3
    text(s, tx, 0.38, W - tx - 0.6, 0.95, title, size=26, font=HEAD, bold=True, color=NAVY,
         anchor=MSO_ANCHOR.MIDDLE, name='Title')
    text(s, 0.6, 7.05, 8, 0.3, 'Amyloid model v2  ·  BMEG 4700V/5700V', size=10, color=MUTED, name='Footer')
    text(s, W - 1.6, 7.05, 1.0, 0.3, str(len(prs.slides)), size=10, color=MUTED, align=PP_ALIGN.RIGHT,
         name='Slide number')
    if notes:
        s.notes_slide.notes_text_frame.text = notes
    return s


def source(slide, txt, y=6.7):
    text(slide, 0.6, y, W - 1.2, 0.3, txt, size=10, color=MUTED, name='Sources')


def stat(slide, x, y, w, h, big, label, fill=TINT, big_color=NAVY, label_color=INK, big_size=34):
    box(slide, x, y, w, h, fill)
    text(slide, x + 0.2, y + 0.12, w - 0.4, h * 0.5, big, size=big_size, font=HEAD, bold=True,
         color=big_color, anchor=MSO_ANCHOR.MIDDLE)
    text(slide, x + 0.2, y + h * 0.55, w - 0.4, h * 0.42, label, size=13, color=label_color)


# =========================================================== 1. title
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
text(s, 0.8, 0.9, 7.4, 0.4, 'BMEG 4700V/5700V  ·  Intro to Computational & Systems Biology', size=14,
     color=GOLD, bold=True)
text(s, 0.8, 1.45, 7.2, 1.9, 'From amyloid to neuron loss', size=44, font=HEAD, bold=True, color=WHITE)
text(s, 0.8, 3.35, 7.0, 1.2, ['A calibrated rule-based model of Alzheimer’s disease across the lifespan',
                              'Corbin Danos, Dason Stieg'],
     size=24, font=HEAD, color=ICE)
text(s, 0.8, 4.75, 7.0, 1.2,
     ['PySB + BioNetGen  ·  human SILK, PET and neuropathology data  ·  PyDREAM ensembles  ·  '
      'stochastic and population analysis'], size=15, color=ICE)
text(s, 0.8, 6.3, 7, 0.4, 'Prof. Leonard Harris  ·  December 2026', size=13, color=ICE)
frame = box(s, 8.3, 1.95, 4.55, 3.55, WHITE, name='diagram frame')
picture(s, 'amyloid_mechanism_v2.png', 8.45, 2.1, w=4.25, h=3.25)
s.notes_slide.notes_text_frame.text = (
    'Goal: model how beta-amyloid builds up over decades, how it drives neuroinflammation, and how that '
    'leads to neuron loss. The model follows the six-step modelling workflow from Lecture 1. Everything is '
    'in PySB, calibrated to human data, and analysed with the methods from the course: sensitivity, '
    'knockouts, PyDREAM and stochastic simulation.')
N_SLIDES[0] += 1

# =========================================================== 2. approach
s = content_slide('Approach: the six steps of building a systems model',
                  notes='Each content slide carries a gold badge with the step it belongs to. Step 7 is '
                        'iteration: the limitations slide at the end is the plan for the next round.')
steps = [('1', 'List what we know', 'Human Aβ kinetics, aggregation chemistry, microglia, neurons: 24 sources'),
         ('2', 'Draw a diagram', '8 species, reactions R1–R27, course notation'),
         ('3', 'Formalize', 'PySB rules, units nM and hours, every parameter sourced or flagged'),
         ('4', 'Simulate', 'BioNetGen network, ODE from age 30 to 90'),
         ('5', 'Compare to data', '5 human targets: PET, SILK, neuron loss'),
         ('6', 'Estimate parameters', 'Least squares, then PyDREAM Bayesian ensemble'),
         ('7', 'Predict & iterate', 'Sensitivity, treatment timing, SSA, populations, APOE')]
cw, gap, x0, y0 = 1.55, 0.18, 0.6, 1.9
for i, (n, head, body) in enumerate(steps):
    x = x0 + i * (cw + gap)
    box(s, x, y0, cw, 3.9, NAVY if n == '7' else TINT)
    badge(s, x + cw / 2 - 0.3, y0 + 0.3, n, d=0.6, fill=GOLD)
    text(s, x + 0.12, y0 + 1.1, cw - 0.24, 0.9, head, size=16, font=HEAD, bold=True,
         color=WHITE if n == '7' else NAVY, align=PP_ALIGN.CENTER)
    text(s, x + 0.12, y0 + 2.0, cw - 0.24, 1.8, body, size=13, color=ICE if n == '7' else INK,
         align=PP_ALIGN.CENTER)
text(s, 0.6, 6.1, 12, 0.5, 'Model choices follow the course case studies: knockdown 70% / overexpression 10×, '
     'a time-to-event readout, Gillespie SSA, PyDREAM.', size=14, color=MUTED)

# =========================================================== 3. what we know
s = content_slide('Amyloid builds up silently for decades before neurons are lost', step='1',
                  notes='These are the human numbers that anchor the model. SILK stable-isotope labelling '
                        'measures Abeta production and clearance directly in people. Clearance slows with '
                        'age, and PET shows plaque rising over about two decades. Only some people become '
                        'amyloid-positive at all. The three questions on the right are what the model is for.')
cards = [('0.147 h⁻¹', 'Aβ42 turnover rate in young adults, measured by SILK [19]'),
         ('−60%', 'Fall in Aβ turnover from age 30 to 80 [3]'),
         ('≈19 yr', 'From amyloid positivity to the PET plateau (AIBL) [21]'),
         ('44%', 'Cognitively normal 90-year-olds who are amyloid-positive [23]')]
for i, (big, lab) in enumerate(cards):
    stat(s, 0.6 + (i % 2) * 3.55, 1.7 + (i // 2) * 2.35, 3.35, 2.1, big, lab, big_size=36)
box(s, 7.9, 1.7, 4.85, 4.45, NAVY)
text(s, 8.2, 1.95, 4.3, 0.5, 'Questions for the model', size=20, font=HEAD, bold=True, color=GOLD)
bullets(s, 8.2, 2.6, 4.3, 3.4,
        ['Which processes set when amyloid and neuron loss begin?',
         'How much do inflammation and microglia matter?',
         'When does treatment need to start?',
         'Why do only some people become amyloid-positive?'], size=16, color=WHITE, space_after=12)
source(s, 'Sources: [3] Patterson 2015; [19] Potter 2013; [21] Villemagne 2013; [23] Jansen 2015')

# =========================================================== 4. diagram
s = content_slide('Mechanism: Aβ aggregation feeds inflammation, and both drive neuron loss', step='2',
                  notes='Read it top to bottom. R1 is production; R2 to R6 are four clearance routes '
                        'that all slow with age. R7 to R11 are aggregation: oligomers, plaque, and '
                        'secondary nucleation on plaque surfaces, which is the positive feedback. '
                        'Microglia are activated by plaque, oligomers, cytokines and debris (R13–R16), '
                        'and they senesce with age. Neurons are stressed by oligomers, amplified by cytokines, '
                        'and dead neurons leave debris that activates microglia, closing the inflammatory loop.')
pic, pw, ph = picture(s, 'amyloid_mechanism_v2.png', 0.6, 1.45, w=7.6, h=5.2)
source(s, 'Rates: production and turnover [19]; age decline [3]; clearance routes [20]; aggregation [4, 5]; TREM2 [7]', y=6.72)
mods = [('R1–R6', 'Production and four clearance routes, all slowing with age'),
        ('R7–R12', 'Aggregation: primary and secondary nucleation, plaque growth and clearance'),
        ('R13–R19', 'Microglia: resting, activated, senescent; renewal'),
        ('R20–R22', 'Cytokines from activated and senescent microglia'),
        ('R23–R27', 'Neurons: stress, recovery, death; debris clearance')]
for i, (r, d) in enumerate(mods):
    y = 1.55 + i * 1.02
    box(s, 8.65, y, 4.1, 0.88, TINT)
    text(s, 8.8, y + 0.08, 1.15, 0.72, r, size=15, font=HEAD, bold=True, color=NAVY, anchor=MSO_ANCHOR.MIDDLE)
    text(s, 9.95, y + 0.08, 2.75, 0.72, d, size=13, color=INK, anchor=MSO_ANCHOR.MIDDLE)

# =========================================================== 5. PySB
s = content_slide('Every arrow is a PySB rule, and every rate has a stated source', step='3',
                  notes='The diagram maps one to one onto rules; the R numbers are comments in the code. '
                        'Units are real: nanomolar and hours, from age 30 to 90. Of 35 parameters, 21 come '
                        'from the literature or are fixed by units, 4 are calibrated, and 10 are assumed and '
                        'flagged. The sensitivity analysis later checks whether the assumed ones matter.')
box(s, 0.6, 1.6, 6.9, 2.75, NAVY)
code = ["Rule('Ab_production', None >> Ab(), J_prod)            # R1",
        "Rule('Ab_bbb_efflux', Ab() >> None, k_bbb)              # R2",
        "Rule('primary_nucleation', Ab() + Ab() | Ao(),",
        "     k_olig, k_dis)                                     # R7-8",
        "Rule('secondary_nucleation',",
        "     Ab() + Ab() + Plq() >> Ao() + Plq(), k_sec)        # R9",
        "Rule('activation_by_plaque',",
        "     Mg(s='rest') >> Mg(s='act'), k_act_P)              # R13",
        "Rule('neuron_stress', N(s='h') >> N(s='st'), k_stress)  # R23"]
text(s, 0.85, 1.72, 6.5, 2.55, code, size=12, font='Courier New', color=WHITE, space_after=3)
for i, (big, lab) in enumerate([('8', 'monomer types'), ('26', 'rules (R1–R27)'), ('nM · h', 'age 30 → 90')]):
    stat(s, 0.6 + i * 2.35, 4.6, 2.2, 1.45, big, lab, big_size=28)
cd = CategoryChartData()
cd.categories = ['Literature or units', 'Calibrated to human data', 'Assumed (flagged)']
cd.add_series('Parameters', (21, 4, 10))
gf = s.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(7.9), Inches(1.5), Inches(4.85), Inches(4.6), cd)
gf.name = 'Parameter sources chart'
ch = gf.chart
ch.has_title = True
ch.chart_title.text_frame.text = 'Where the 35 parameters come from'
tp = ch.chart_title.text_frame.paragraphs[0]
tp.runs[0].font.size, tp.runs[0].font.bold, tp.runs[0].font.name = Pt(15), True, BODY
tp.runs[0].font.color.rgb = INK
ch.has_legend = True
ch.legend.position = XL_LEGEND_POSITION.BOTTOM
ch.legend.include_in_layout = False
ch.legend.font.size, ch.legend.font.name = Pt(12), BODY
ch.legend.font.color.rgb = INK
plot = ch.plots[0]
plot.has_data_labels = True
dl = plot.data_labels
dl.number_format, dl.number_format_is_linked = '0', False
dl.show_value = True
dl.show_category_name = False
dl.font.size, dl.font.bold, dl.font.name = Pt(16), True, BODY
dl.font.color.rgb = WHITE
for pt, col in zip(plot.series[0].points, (BLUE, GOLD, MUTED)):
    pt.format.fill.solid()
    pt.format.fill.fore_color.rgb = col
    pt.format.line.color.rgb = WHITE

# =========================================================== 6. calibration
s = content_slide('Calibrated to human data, the model matches all five targets', step='5',
                  notes='Four parameters were fitted by least squares to five human targets. T1, onset at 65, '
                        'defines a reference individual; the others are AIBL PET, SILK deposition and '
                        'entorhinal neuron loss. Soluble Abeta falling by about a third was not fitted and '
                        'matches CSF data. The fitted enrichment factor is the most interesting number: '
                        'in vitro aggregation needs local Abeta about 5,000 times above CSF levels to act '
                        'on a decades timescale.')
picture(s, 'amyloid_results_v2.png', 0.6, 1.45, w=8.0, h=5.2)
rows = [('Target', 'Data', 'Model'),
        ('T1 amyloid+ (SUVR 1.5)', 'age 65*', '64.9'),
        ('T2 SUVR 1.2 → 1.5', '12.0 yr [21]', '12.5 yr'),
        ('T3 SUVR, +19 yr', '≈2.2 [21]', '2.21'),
        ('T4 deposition', '0.052 h⁻¹ [3]', '0.052'),
        ('T5 neuron loss, +10 yr', '≈60% [18,22]', '60%')]
tbl = s.shapes.add_table(len(rows), 3, Inches(8.85), Inches(1.5), Inches(3.9), Inches(2.6)).table
for j, wdt in enumerate((1.85, 1.15, 0.9)):
    tbl.columns[j].width = Inches(wdt)
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.text = val
        c.margin_left = c.margin_right = Inches(0.06)
        p = c.text_frame.paragraphs[0]
        p.runs[0].font.size = Pt(12)
        p.runs[0].font.name = BODY
        p.runs[0].font.bold = i == 0
        p.runs[0].font.color.rgb = WHITE if i == 0 else INK
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 else WHITE)
text(s, 8.85, 4.15, 3.9, 0.3, '* reference individual (assumed)', size=10, color=MUTED)
box(s, 8.85, 4.6, 3.9, 1.95, NAVY)
text(s, 9.05, 4.7, 3.5, 0.75, 'f_enrich ≈ 5,000', size=26, font=HEAD, bold=True, color=GOLD,
     anchor=MSO_ANCHOR.MIDDLE)
text(s, 9.05, 5.45, 3.55, 1.05, 'In vitro aggregation needs ~5,000× local Aβ enrichment to act over decades',
     size=13, color=WHITE)
source(s, 'Sources: [3] Patterson 2015; [18] Gómez-Isla 1996; [21] Villemagne 2013; [22] Bateman 2012', y=6.72)

# =========================================================== 7. PyDREAM
s = content_slide('PyDREAM turns one best fit into a posterior ensemble with uncertainty bands', step='6',
                  notes='Same four parameters, sampled with DREAM-ZS: five chains, 3,000 iterations, '
                        'Gelman-Rubin at most 1.03. All four are well identified, within a 1.6- to 3.2-fold '
                        'range. The strongest trade-off is between aggregation enrichment and neuron death '
                        'rate: neuron-loss data alone cannot tell a more toxic species from more vulnerable '
                        'neurons. Panel F already hints at the next slide: treatment benefit at 65 varies a lot.')
picture(s, 'ensemble_v2.png', 0.6, 1.45, w=8.6, h=5.2)
for i, (big, lab) in enumerate([('≤ 1.03', 'Gelman-Rubin, 5 chains × 3,000 iterations'),
                                ('1.6–3.2×', 'Width of the 95% credible intervals'),
                                ('r = −0.83', 'Trade-off between aggregation enrichment and neuron death rate')]):
    stat(s, 9.45, 1.5 + i * 1.75, 3.3, 1.6, big, lab, big_size=28)
source(s, 'Method: [24] Shockley, Vrugt & Lopez 2018 (PyDREAM)')

# =========================================================== 8. sensitivity
s = content_slide('The amyloid arm dominates: Aβ turnover moves neuron loss by decades, inflammation by ≤ 3 years',
                  step='7',
                  notes='Necroptosis-style analysis: each parameter knocked down 70% or overexpressed tenfold, '
                        'with age at 50% neuron loss as the time-to-event readout. Production, clearance, '
                        'enrichment and secondary nucleation shift it by 15 to 40 years. Inflammatory '
                        'parameters shift it by 3 years at most. A TREM2 knockout has no effect because modelled '
                        'oligomer levels sit far below its measured affinity.')
picture(s, 'sensitivity_v2.png', 0.6, 1.4, w=12.1, h=4.75)
text(s, 0.6, 6.2, 12.1, 0.5,
     [[('Readout: ', {'bold': True}), 'age at 50% neuron loss (baseline 70.8).  ',
       ('Clearance −30%: ', {'bold': True}), '12 yr earlier.  ',
       ('TREM2 KO: ', {'bold': True}), 'no effect (oligomer far below K_D [7]).']], size=14)

# =========================================================== 9. timing
s = content_slide('Treat early: the anti-amyloid benefit closes about 5 years after amyloid positivity',
                  step='7',
                  notes='Treatment start age swept from 40 to 85 over 200 posterior parameter sets. An antibody '
                        'started at 40 delays 50% neuron loss by about 16 years; at 65 by about 4; by 70, '
                        'nothing. Measured against each person’s own positivity age, the window closes about '
                        '5 years after positivity. Before about 63 the antibody beats the BACE inhibitor; after '
                        'that, cutting production is slightly better. This fits the reasoning behind prevention '
                        'trials, though the model was not fitted to trial data.')
picture(s, 'timing_sweep_v2.png', 0.6, 1.4, w=12.1, h=4.2)
for i, (big, lab) in enumerate([('+16 yr', 'antibody started at 40'), ('+4 yr', 'started at 65'),
                                ('0 yr', 'started at 70'), ('≈63', 'antibody ↔ BACE inhibitor swap rank')]):
    box(s, 0.6 + i * 3.08, 5.75, 2.9, 0.88, TINT)
    text(s, 0.75 + i * 3.08, 5.8, 1.35, 0.78, big, size=24, font=HEAD, bold=True, color=NAVY,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 2.05 + i * 3.08, 5.8, 1.4, 0.78, lab, size=12, color=INK, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 6.72, 12.1, 0.3, 'Delay in age at 50% neuron loss; median over 200 posterior parameter sets',
     size=10, color=MUTED)

# =========================================================== 10. SSA
s = content_slide('Intrinsic noise cannot explain who becomes amyloid-positive', step='7',
                  notes='Case Study 1 asks whether cell-to-cell variability comes from intrinsic noise. Here the '
                        'model was rescaled to copy numbers in a small volume and run with Gillespie SSA in '
                        'BioNetGen. Even at 1.7 cubic microns every run becomes positive, within a couple of '
                        'years of each other. The spread falls as one over the square root of volume, so at the '
                        'scale PET measures it is about ten to the minus four years. The variation must come '
                        'from differences between people instead.')
picture(s, 'stochastic_v2.png', 0.6, 1.4, w=12.1, h=4.2)
cards = [('100%', 'of SSA runs become amyloid-positive, even at V ≈ 1.7 µm³'),
         ('−0.46', 'Log-log slope of onset spread vs volume (theory: −0.5)'),
         ('≈10⁻⁴ yr', 'Extrapolated spread at one PET voxel: negligible')]
for i, (big, lab) in enumerate(cards):
    box(s, 0.6 + i * 4.1, 5.75, 3.9, 0.95, TINT)
    text(s, 0.75 + i * 4.1, 5.8, 1.6, 0.85, big, size=22, font=HEAD, bold=True, color=NAVY,
         anchor=MSO_ANCHOR.MIDDLE)
    text(s, 2.35 + i * 4.1, 5.8, 2.05, 0.85, lab, size=12, color=INK, anchor=MSO_ANCHOR.MIDDLE)

# =========================================================== 11. population
s = content_slide('Differences in Aβ turnover reproduce population prevalence, but need a 77% spread',
                  step='7',
                  notes='Each virtual person gets their own production and clearance rate. Two population '
                        'parameters were fitted to Jansen 2015: 10 percent positive at 50 and 44 percent at 90. '
                        'Simulated directly, 1,000 people give 10.3 and 42.9 percent. The production-to-clearance '
                        'ratio largely decides who becomes positive. But it takes a 77 percent coefficient of '
                        'variation, which implies a 47-fold range of young soluble Abeta. That is probably '
                        'too wide, so something else must also differ between people.')
picture(s, 'population_v2.png', 0.6, 1.4, w=7.4, h=5.3)
box(s, 8.3, 1.5, 4.45, 2.0, TINT)
text(s, 8.5, 1.6, 4.1, 0.6, 'Fitted to Jansen 2015 [23]', size=16, font=HEAD, bold=True, color=NAVY)
text(s, 8.5, 2.2, 4.1, 1.2, [[('10.3% ', {'bold': True}), 'positive at 50 (data 10%)'],
                             [('42.9% ', {'bold': True}), 'positive at 90 (data 44%)']], size=15)
box(s, 8.3, 3.7, 4.45, 2.85, NAVY)
text(s, 8.5, 3.8, 4.1, 0.8, 'CV ≈ 77%', size=30, font=HEAD, bold=True, color=GOLD, anchor=MSO_ANCHOR.MIDDLE)
text(s, 8.5, 4.6, 4.1, 1.9, ['Spread needed in production and clearance.',
                             'Implies a 47-fold range of young soluble Aβ42: probably too wide, '
                             'so other factors must differ too.'], size=14, color=WHITE)
source(s, 'Data: [23] Jansen et al. 2015, cognitively normal participants', y=6.72)

# =========================================================== 12. APOE
s = content_slide('APOE as a clearance modifier fits better than as an aggregation modifier, but not well',
                  step='7',
                  notes='APOE genotype was added as discrete subgroups and fitted to seven numbers from Jansen, '
                        'including the age at which 15 percent of each genotype is positive. Comparing '
                        'mechanisms by AIC: clearance wins, aggregation is worse by 12, and the combined model '
                        'switches aggregation off. APOE lowers the spread needed to 57 percent. But no version '
                        'fits well: epsilon3/epsilon4 turns positive about 12 years too early, and the carrier '
                        'ratio is 8 times at 50 versus 2 to 3 in the data. In this model onset depends too '
                        'steeply on Abeta load.')
picture(s, 'apoe_mechanism_v2.png', 0.6, 1.4, w=7.4, h=5.3)
rows = [('APOE acts on', 'χ² (dof)', 'ΔAIC'), ('Clearance', '26.6 (3)', '0'), ('Aggregation', '38.6 (3)', '+12.1'),
        ('Both', '26.6 (1)', '+4.0')]
tbl = s.shapes.add_table(4, 3, Inches(8.3), Inches(1.5), Inches(4.45), Inches(1.7)).table
for j, wdt in enumerate((1.9, 1.35, 1.2)):
    tbl.columns[j].width = Inches(wdt)
for i, row in enumerate(rows):
    for j, val in enumerate(row):
        c = tbl.cell(i, j)
        c.text = val
        p = c.text_frame.paragraphs[0]
        p.runs[0].font.size, p.runs[0].font.name = Pt(14), BODY
        p.runs[0].font.bold = i == 0 or (i == 1)
        p.runs[0].font.color.rgb = WHITE if i == 0 else INK
        c.fill.solid()
        c.fill.fore_color.rgb = NAVY if i == 0 else (TINT if i % 2 else WHITE)
bullets(s, 8.3, 3.45, 4.45, 3.2,
        [[('Spread needed: ', {'bold': True}), '77% → 57% with APOE'],
         [('Per ε4 allele: ', {'bold': True}), 'clearance ×0.41'],
         [('Misfit: ', {'bold': True}), 'ε3/ε4 positive ~12 yr too early'],
         [('Not fitted: ', {'bold': True}), 'carrier ratio 8× at 50 vs 2–3× [23]']], size=14, space_after=8)
source(s, 'Data: [23] Jansen et al. 2015 (age at 15% positive by genotype; overall prevalence)', y=6.72)

# =========================================================== 13. limitations
s = content_slide('What the model gets wrong, and what the next iteration changes', step='7',
                  notes='Step seven is iteration. These are the known failures, with the fix for each. The '
                        'most important one is neuron timing: the model loses half the vulnerable neurons '
                        'about 4 years after positivity, while Jansen estimates 20 to 30 years from positivity '
                        'to dementia. The neuron target came from an inherited, faster form of AD. Plaque '
                        'saturation would fix the PET overshoot and make onset less steep, which should help '
                        'the APOE fit too.')
pairs = [('PET keeps rising', 'SUVR 2.4 at 90 vs plateau ≈2.2 [21]', 'Add plaque saturation'),
         ('Neuron loss too soon', '≈4 yr after positivity vs 20–30 yr to dementia [23]',
          'Re-anchor the neuron module to sporadic AD'),
         ('APOE pattern', 'ε3/ε4 too early; carrier ratio too high in midlife',
          'Person-specific clearance decline; digitized genotype curves'),
         ('Thin data for inflammation', '10 of 35 parameters assumed (mostly microglia and neurons)',
          'Cytokine and microglia time-courses; PyDREAM on more parameters')]
text(s, 0.6, 1.5, 6, 0.4, 'Problem', size=16, font=HEAD, bold=True, color=MUTED)
text(s, 7.65, 1.5, 5, 0.4, 'Next iteration', size=16, font=HEAD, bold=True, color=MUTED)
for i, (head, detail, fix) in enumerate(pairs):
    y = 2.0 + i * 1.15
    box(s, 0.6, y, 6.75, 1.0, TINT)
    text(s, 0.8, y + 0.07, 6.4, 0.42, head, size=16, bold=True, color=NAVY)
    text(s, 0.8, y + 0.5, 6.4, 0.45, detail, size=13, color=INK)
    arr = s.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(7.45), Inches(y + 0.33), Inches(0.35), Inches(0.34))
    arr.fill.solid()
    arr.fill.fore_color.rgb = GOLD
    arr.line.fill.background()
    box(s, 7.9, y, 4.85, 1.0, NAVY)
    text(s, 8.1, y + 0.07, 4.5, 0.86, fix, size=14, color=WHITE, anchor=MSO_ANCHOR.MIDDLE)
text(s, 0.6, 6.65, 12, 0.3, 'Not modelled: tau, astrocytes, Aβ40.', size=12, color=MUTED)

# =========================================================== 14. conclusions
s = prs.slides.add_slide(BLANK)
bg(s, NAVY)
N_SLIDES[0] += 1
text(s, 0.8, 0.6, 11.5, 0.9, 'Take-home messages', size=36, font=HEAD, bold=True, color=WHITE)
msgs = [('Aβ turnover sets the clock', 'Production and clearance shift neuron loss by decades; '
                                       'inflammation in this model only amplifies.'),
        ('Earlier is better', 'Anti-amyloid benefit falls from ~16 yr (start at 40) to ~4 yr (65); '
                              'the window closes ~5 yr after positivity.'),
        ('Variation is between people', 'Reaction noise averages out; who becomes positive must come from '
                                        'differences between people, which APOE only partly explains.'),
        ('The model tells us what to measure', 'In vivo aggregation enrichment, neuron timing in sporadic AD, '
                                               'and Aβ clearance by APOE genotype.')]
for i, (h, b) in enumerate(msgs):
    x = 0.8 + (i % 2) * 6.05
    y = 1.85 + (i // 2) * 2.45
    badge(s, x, y + 0.05, str(i + 1), d=0.6)
    text(s, x + 0.8, y, 4.9, 0.6, h, size=20, font=HEAD, bold=True, color=GOLD)
    text(s, x + 0.8, y + 0.65, 4.9, 1.5, b, size=16, color=WHITE)
text(s, 0.8, 6.7, 11.5, 0.4, 'Code, figures and notes: github.com/corbinda-coder/BetaAmyloidModel',
     size=12, color=ICE)
s.notes_slide.notes_text_frame.text = (
    'Four messages. One: in this model the amyloid arm, meaning production and clearance, sets the timing; '
    'inflammation amplifies but does not drive. Two: treatment timing matters more than drug choice. '
    'Three: who becomes amyloid-positive is decided by differences between people, not chance. Four: the '
    'model points to specific measurements that would improve it.')

# =========================================================== 15. references
s = content_slide('References (cited in this talk)',
                  notes='Full reference list with DOIs for all 24 sources is in parameter_sources_v2.py.')
refs = [
    '[3] Patterson, B. W. et al. Age and amyloid effects on human central nervous system amyloid-beta kinetics. Ann. Neurol. 78, 439–453 (2015).',
    '[4] Michaels, T. C. T. et al. Dynamics of oligomer populations formed during the aggregation of Alzheimer’s Aβ42 peptide. Nat. Chem. 12, 445–451 (2020).',
    '[5] Cohen, S. I. A. et al. Proliferation of amyloid-β42 aggregates occurs through a secondary nucleation mechanism. PNAS 110, 9758–9763 (2013).',
    '[7] Zhao, Y. et al. TREM2 is a receptor for β-amyloid that mediates microglial function. Neuron 97, 1023–1031 (2018).',
    '[18] Gómez-Isla, T. et al. Profound loss of layer II entorhinal cortex neurons occurs in very mild Alzheimer’s disease. J. Neurosci. 16, 4491–4500 (1996).',
    '[19] Potter, R. et al. Increased in vivo amyloid-β42 production, exchange, and loss in presenilin mutation carriers. Sci. Transl. Med. 5, 189ra77 (2013).',
    '[20] Roberts, K. F. et al. Amyloid-β efflux from the central nervous system into the plasma. Ann. Neurol. 76, 837–844 (2014).',
    '[21] Villemagne, V. L. et al. Amyloid β deposition, neurodegeneration, and cognitive decline in sporadic Alzheimer’s disease. Lancet Neurol. 12, 357–367 (2013).',
    '[22] Bateman, R. J. et al. Clinical and biomarker changes in dominantly inherited Alzheimer’s disease. N. Engl. J. Med. 367, 795–804 (2012).',
    '[23] Jansen, W. J. et al. Prevalence of cerebral amyloid pathology in persons without dementia: a meta-analysis. JAMA 313, 1924–1938 (2015).',
    '[24] Shockley, E. M., Vrugt, J. A. & Lopez, C. F. PyDREAM: high-dimensional parameter inference for biological models in Python. Bioinformatics 34, 695–697 (2018).',
]
text(s, 0.6, 1.5, 12.1, 5.2, refs, size=12, color=INK, space_after=7)
text(s, 0.6, 6.7, 12.1, 0.3, 'Numbering follows the model’s full source list (24 references, all DOI-checked).',
     size=10, color=MUTED)

# detailed speaker notes (slide_notes_v2.py) replace the short notes set above
from slide_notes_v2 import NOTES
assert len(NOTES) == len(prs.slides)
for slide, note in zip(prs.slides, NOTES):
    slide.notes_slide.notes_text_frame.text = note.strip()

prs.save(OUT)
print(f'saved {OUT} ({len(prs.slides)} slides)')
