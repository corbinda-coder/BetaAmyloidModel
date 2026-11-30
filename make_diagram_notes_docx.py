"""Build the Word version of the v1b diagram notes (diagram + walkthrough + tables).

Usage: python make_diagram_notes_docx.py amyloid_mechanism_v1b.png "Amyloid Model - Diagram Notes v1b.docx"
Needs python-docx (pip install python-docx).
"""
import os
import sys
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

img, out = sys.argv[1], sys.argv[2]

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parameter_sources as ps  # reference list + per-parameter sourcing (single source of truth)
c = ps.cite

ACCENT = RGBColor(0x1F, 0x4E, 0x79)
GREY = RGBColor(0x59, 0x59, 0x59)

doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Inches(8.5), Inches(11)
for side in ('left_margin', 'right_margin'):
    setattr(sec, side, Inches(0.85))
sec.top_margin = sec.bottom_margin = Inches(0.8)

st = doc.styles
st['Normal'].font.name = 'Calibri'
st['Normal'].font.size = Pt(11)
st['Normal'].paragraph_format.space_after = Pt(6)
for name, size, before, after in (('Title', 24, 0, 4), ('Heading 1', 15, 16, 6),
                                  ('Heading 2', 12.5, 12, 4)):
    s = st[name]
    s.font.name = 'Calibri'
    s.font.size = Pt(size)
    s.font.bold = True
    s.font.color.rgb = ACCENT
    s.paragraph_format.space_before = Pt(before)
    s.paragraph_format.space_after = Pt(after)
    s.paragraph_format.keep_with_next = True
    rpr = s.element.get_or_add_rPr()
    rfonts = rpr.find(qn('w:rFonts'))
    if rfonts is None:
        rfonts = OxmlElement('w:rFonts'); rpr.append(rfonts)
    for a in ('w:ascii', 'w:hAnsi', 'w:cs', 'w:eastAsia'):
        rfonts.set(qn(a), 'Calibri')
    for a in ('w:asciiTheme', 'w:hAnsiTheme', 'w:cstheme', 'w:eastAsiaTheme'):
        rfonts.attrib.pop(qn(a), None)
st['List Bullet'].paragraph_format.space_after = Pt(3)
st['List Number'].paragraph_format.space_after = Pt(3)


def rich(p, text):
    """Add text where **bold** segments are bolded."""
    parts = text.split('**')
    for i, part in enumerate(parts):
        if part:
            p.add_run(part).bold = (i % 2 == 1)
    return p


def para(text, style=None, italic=False, color=None, size=None, align=None):
    p = doc.add_paragraph(style=style)
    rich(p, text)
    for r in p.runs:
        if italic: r.italic = True
        if color: r.font.color.rgb = color
        if size: r.font.size = Pt(size)
    if align is not None:
        p.alignment = align
    return p


def bullets(items, style='List Bullet'):
    for t in items:
        para(t, style=style)


def shade(cell, hex_fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement('w:shd')
    shd.set(qn('w:val'), 'clear'); shd.set(qn('w:color'), 'auto'); shd.set(qn('w:fill'), hex_fill)
    tcPr.append(shd)


def table(header, rows, widths, font=9.5):
    t = doc.add_table(rows=1, cols=len(header))
    t.style = 'Table Grid'
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, h in enumerate(header):
        c = t.rows[0].cells[i]
        c.text = ''
        r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(font)
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
        shade(c, '1F4E79')
    # repeat header row on page breaks
    trPr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement('w:tblHeader'); th.set(qn('w:val'), 'true'); trPr.append(th)
    for n, row in enumerate(rows):
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ''
            p = cells[i].paragraphs[0]
            rich(p, v)
            for r in p.runs:
                r.font.size = Pt(font)
            if n % 2 == 1:
                shade(cells[i], 'EAF1F8')
    last = len(t.rows) - 1
    for n, row in enumerate(t.rows):
        cs = OxmlElement('w:cantSplit'); cs.set(qn('w:val'), 'true')
        row._tr.get_or_add_trPr().append(cs)          # never split a row across pages
        for i, w in enumerate(widths):
            row.cells[i].width = Inches(w)
            for p in row.cells[i].paragraphs:
                p.paragraph_format.space_after = Pt(1)
                if n < last:                           # keep the whole table on one page
                    p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t


# ------------------------------------------------------------------ title
doc.add_paragraph('Aβ Accumulation, Neuroinflammation and Neurodegeneration', style='Title')
para('Mechanistic diagram and walkthrough: PySB model amyloid_model.py (v1), diagram revision v1b',
     color=GREY, size=11.5)
para('BMEG 4700V/5700V: Intro to Computational & Systems Biology · November 17, 2026',
     color=GREY, size=10)

# ---------------------------------------------------------------- diagram
doc.add_heading('Mechanistic diagram', level=1)
pic = doc.add_paragraph()
pic.alignment = WD_ALIGN_PARAGRAPH.CENTER
pic.add_run().add_picture(img, width=Inches(6.8))
para('Figure 1. Mechanistic schematic of the v1 model. Every arrow carries a reaction number (R1–R26) '
     'that matches the # R# tag on the corresponding rule in amyloid_model.py. The model has 8 monomer types '
     'and 25 PySB rules, giving 26 reactions because R3-4 is reversible. Time is in years and amounts are '
     'in normalized units.', italic=True, color=GREY, size=9.5)

doc.add_heading('How to read the diagram', level=2)
table(['Symbol', 'Meaning'], [
    ['Solid black arrow', 'Conversion or state change: the reactant is consumed'],
    ['Dashed green arrow', 'Stimulation: the source raises the rate but is **not consumed** '
                           '(e.g. oligomers stress neurons)'],
    ['Dashed purple line ending in ○', 'Catalysed removal: microglia phagocytose that Aβ pool'],
    ['Red ∅', 'Synthesis from an unmodeled source'],
    ['Red ✕', 'Degradation or clearance'],
    ['Badge r / a / s', 'Microglia: resting / activated / senescent'],
    ['Badge h / st', 'Neuron: healthy / stressed'],
], [2.2, 4.6])

# ------------------------------------------------------------- walkthrough
doc.add_heading('Walkthrough: following the diagram', level=1)
para('This section reads the diagram in the order the biology happens. Reaction numbers (R#) match the arrows '
     'on the diagram and the rules in the code. Bracketed numbers such as [3] refer to the References at the end. '
     'They support the **biology**; the v1 rate values themselves are assumed (see Parameter sources).')

doc.add_heading('The big picture', level=2)
para('Aβ builds up in the brain. Microglia try to clear it, but chronic stimulation and aging wear them down. '
     'Activated and senescent microglia release inflammatory cytokines. Neurons are damaged both by toxic Aβ '
     'oligomers and by those cytokines. When neurons die, their debris inflames the microglia further. The result '
     'is a set of **self-reinforcing loops**, which explains the model\'s long silent phase followed by '
     'accelerating damage.')

doc.add_heading('1. Aβ is made, cleared and aggregates (pink panel)', level=2)
bullets([
    f'**R1:** Aβ monomer is produced at a constant rate, standing in for APP cleavage by β- and γ-secretase. '
    f'In humans, Aβ is synthesized at about 7 %/h {c("Bateman2006", "Mawuenyega2010")}.',
    f'**R2:** Some monomer is broken down directly by enzymes (neprilysin, IDE). Real soluble-Aβ turnover takes '
    f'hours and slows with age {c("Patterson2015")}.',
    f'**R3-4:** Two monomers can join into a soluble **oligomer**, and the oligomer can fall apart again. '
    f'Oligomers are the most toxic form of Aβ {c("Shankar2008", "Lambert1998")}, and most dissociate rather than '
    f'convert to fibrils {c("Michaels2020")}.',
    f'**R5:** Occasionally an oligomer **nucleates** a new plaque {c("Michaels2020", "Cohen2013")}.',
    f'**R6:** Existing plaque recruits oligomers and grows (**templated growth**). This is autocatalytic: the more '
    f'plaque there is, the faster it grows. In vitro, fibril surfaces catalyse new aggregates (secondary '
    f'nucleation) {c("Cohen2013")}. This is **loop 1**.',
])

doc.add_heading('2. Microglia clear Aβ (purple lines and ✕ marks)', level=2)
para('Each Aβ pool has a red ✕ beneath it for clearance by microglial phagocytosis. The purple lines show '
     'which microglial state does the clearing:')
bullets([
    f'**Resting microglia (r)** clear monomer (**R7**) and oligomer (**R8**) efficiently. Soluble Aβ is taken up '
    f'by macropinocytosis {c("Mandrekar2009")}, and TREM2 binds oligomers {c("Zhao2018")}.',
    f'**Activated microglia (a)** still clear monomer (**R9**) and oligomer (**R10**), but at only **30% '
    f'efficiency**. They are the only cells that touch plaque, and they clear it slowly (**R11**) '
    f'{c("Madrasi2021")}. Inflammasome (NLRP3) activation impairs microglial phagocytosis {c("Heneka2013")}.',
    f'**Senescent microglia (s)** clear nothing. Dystrophic (senescent) microglia accumulate in aging and AD '
    f'{c("Streit2009")}.',
])
para('So whenever microglia shift out of the resting state, Aβ clearance drops.')

doc.add_heading('3. Microglia switch states (blue panel)', level=2)
bullets([
    f'**R12–15, activation:** resting microglia become activated. Four stimuli feed the green bus into the '
    f'activation step, and none of them is used up {c("Chamberland2024", "Proctor2013")}: **R12** oligomers, '
    f'**R13** plaque, **R14** cytokines and **R15** neuron debris (DAMPs).',
    f'**R16, resolution:** activated microglia calm back down to resting {c("Proctor2013")}.',
    f'**R17, aging:** resting microglia slowly and irreversibly become senescent. Over decades this steadily '
    f'removes the clearance capacity {c("Streit2009")}. Real microglia also renew (≈28 %/yr in humans '
    f'{c("Reu2017")}), which v1 leaves out.',
])

doc.add_heading('4. Inflammation (orange panel)', level=2)
bullets([
    f'**R18:** activated microglia secrete cytokines (IL-1β, TNF-α). Fibrillar Aβ triggers IL-1β through the '
    f'NLRP3 inflammasome {c("Halle2008", "Heneka2013")}.',
    '**R19:** senescent microglia also secrete cytokines. This is the senescence-associated secretory phenotype '
    '(SASP), a chronic low-level output that never shuts off.',
    f'**R20:** cytokines decay quickly {c("HaoFriedman2016")}.',
    'Cytokines activate more microglia (**R14**), which release more cytokines. This is **loop 2**, the '
    'inflammatory positive feedback.',
])

doc.add_heading('5. Neurons are damaged (green panel)', level=2)
bullets([
    f'**R21 and R22, stress:** healthy neurons (h) become stressed (st). The two drivers, shown as two green dots '
    f'on the stress arrow, are toxic oligomers (**R21**, the long line over the top) '
    f'{c("Shankar2008", "Lambert1998")} and cytokines (**R22**).',
    '**R23, recovery:** stressed neurons can recover to healthy.',
    f'**R24, death:** stressed neurons that don\'t recover die. Each death adds to the cumulative dead count and '
    f'leaves **debris**. In human AD, about 60% of entorhinal layer II neurons are already lost at the very mild '
    f'stage {c("GomezIsla1996")}.',
    f'**R25 and R26:** debris is cleared by resting microglia (**R25**) or decays on its own (**R26**) '
    f'{c("HaoFriedman2016")}.',
    'Debris activates microglia through the bottom line, **R15**, so neuron death fuels more inflammation. '
    'This is **loop 3**.',
])

doc.add_heading('6. Why the disease accelerates', level=2)
para('The loops interact:')
bullets([
    '**Plaque self-templating (R6)** makes Aβ build-up speed up once plaque exists.',
    '**Inflammatory feedback (R14 ↔ R18):** cytokines activate microglia, which make more cytokines.',
    '**Damage feedback (R24 → R15):** dead neurons leave debris that activates microglia.',
    '**Aging (R17 → R19):** senescence permanently lowers clearance and adds chronic cytokine output.',
], style='List Number')
para('Every route into the activated or senescent state lowers Aβ clearance. More Aβ means more oligomers and '
     'plaque, which means more activation. That is the vicious cycle at the center of the model. In v1 '
     'simulations, aging (R17) is the main driver, and the cytokine loop (loop 2) is still weak.')

doc.add_heading('Where to intervene', level=2)
table(['Intervention', 'Diagram target'], [
    ['Anti-amyloid antibody (e.g. lecanemab)', 'Increase R11 (plaque clearance), or R8/R10'],
    ['BACE / secretase inhibitor', 'Decrease R1'],
    ['Anti-inflammatory drug', 'Increase R20, or decrease R14 and R18'],
    ['Senolytic', 'Decrease R17 / R19'],
    ['Neuroprotection', 'Increase R23, or decrease R21, R22 and R24'],
], [3.0, 3.8])

# -------------------------------------------------------------- reference
doc.add_heading('Reference tables', level=1)
doc.add_heading('Key species', level=2)
table(['Species (PySB monomer)', 'States', 'Role in the model'], [
    ['Aβ monomer (Abm)', '—', 'Produced from APP; degraded by neprilysin/IDE; aggregates into oligomers'],
    ['Aβ oligomer (Abo)', '—', 'Soluble toxic species; seeds plaque; activates microglia; stresses neurons'],
    ['Plaque (Plq)', '—', 'Fibrillar Aβ; grows by templating; activates microglia; slow clearance'],
    ['Microglia (Mg)', 'rest, act, sen', 'Clear Aβ (activated cells at 30% efficiency); secrete cytokines; '
                                         'age into senescence'],
    ['Cytokines (Cyt)', '—', 'Lumped IL-1β/TNF-α; activate microglia (feedback); stress neurons'],
    ['Neuron (N)', 'h, st', 'Healthy ⇄ stressed; stressed neurons can die'],
    ['Debris (Deb)', '—', 'DAMPs from dead neurons; activate microglia'],
    ['Dead (Dead)', '—', 'Counter of cumulative neuron deaths (observable only)'],
], [1.75, 1.05, 4.0])

SRC = {r: (c(*k) if k else '—') for r, _, _, _, _, k in ps.PARAMETERS}
SRC['R9'] = SRC['R10'] = SRC['R9-10']
doc.add_heading('Reaction list', level=2)
RX = [
    ['R1', 'Ab_production', '∅ → Aβm', 'k_prod = 1.0'],
    ['R2', 'Ab_degradation', 'Aβm → ∅ (neprilysin, IDE)', 'k_deg = 0.5'],
    ['R3-4', 'oligomerization', '2 Aβm ⇌ Aβo', 'k_olig = 1.0 / k_dis = 0.5'],
    ['R5', 'plaque_nucleation', 'Aβo → Plq', 'k_nuc = 0.02'],
    ['R6', 'plaque_growth', 'Aβo + Plq → 2 Plq', 'k_grow = 2.0'],
    ['R7', 'clear_Abm_rest', 'Mg(r) + Aβm → Mg(r)', 'k_clr_m = 5.0'],
    ['R8', 'clear_Abo_rest', 'Mg(r) + Aβo → Mg(r)', 'k_clr_o = 2.0'],
    ['R9', 'clear_Abm_act', 'Mg(a) + Aβm → Mg(a)', 'k_clr_m·f_act = 1.5'],
    ['R10', 'clear_Abo_act', 'Mg(a) + Aβo → Mg(a)', 'k_clr_o·f_act = 0.6'],
    ['R11', 'clear_Plq_act', 'Mg(a) + Plq → Mg(a)', 'k_clr_p = 0.05'],
    ['R12', 'activate_by_Abo', 'Mg(r) + Aβo → Mg(a) + Aβo', 'k_act_o = 2.0'],
    ['R13', 'activate_by_Plq', 'Mg(r) + Plq → Mg(a) + Plq', 'k_act_p = 0.5'],
    ['R14', 'activate_by_Cyt', 'Mg(r) + Cyt → Mg(a) + Cyt', 'k_act_c = 1.0'],
    ['R15', 'activate_by_Deb', 'Mg(r) + Deb → Mg(a) + Deb', 'k_act_d = 1.0'],
    ['R16', 'resolution', 'Mg(a) → Mg(r)', 'k_res = 1.5'],
    ['R17', 'senescence', 'Mg(r) → Mg(s)', 'k_sen = 0.03'],
    ['R18', 'cytokine_act', 'Mg(a) → Mg(a) + Cyt', 'k_cyt_a = 1.0'],
    ['R19', 'cytokine_sen', 'Mg(s) → Mg(s) + Cyt (SASP)', 'k_cyt_s = 0.3'],
    ['R20', 'cytokine_decay', 'Cyt → ∅', 'k_cyt_d = 5.0'],
    ['R21', 'stress_by_Abo', 'N(h) + Aβo → N(st) + Aβo', 'k_str_o = 0.5'],
    ['R22', 'stress_by_Cyt', 'N(h) + Cyt → N(st) + Cyt', 'k_str_c = 0.5'],
    ['R23', 'recovery', 'N(st) → N(h)', 'k_rec = 1.0'],
    ['R24', 'neuron_death', 'N(st) → Deb + Dead', 'k_die = 0.1'],
    ['R25', 'debris_clear', 'Mg(r) + Deb → Mg(r)', 'k_dcl = 2.0'],
    ['R26', 'debris_decay', 'Deb → ∅', 'k_ddeg = 0.5'],
]
table(['R#', 'PySB rule', 'Reaction', 'Rate parameter (/yr)', 'Lit.'],
      [row + [SRC[row[0]]] for row in RX], [0.5, 1.35, 2.3, 1.95, 0.7], font=9)
para('All reactions use mass-action kinetics. Every rate value is assumed (illustrative), not fitted to data. '
     'The Lit. column points to the closest published value, detailed in the next table.',
     italic=True, color=GREY, size=9.5)

doc.add_heading('Parameter sources', level=2)
para('No v1 value was taken from a paper. Each was chosen by hand in normalized units (time in years). The table '
     'gives the basis of each v1 value and the closest published value for comparison. The comparison is not the '
     'source of the v1 numbers; it identifies the measurements a calibrated v2 should use.'
     ).paragraph_format.keep_with_next = True
table(['R#', 'Parameter', 'v1 value', 'Closest published value', 'Ref.'],
      [[r, name, val, lit, c(*keys) if keys else '—'] for r, name, val, basis, lit, keys in ps.PARAMETERS],
      [0.5, 1.05, 0.85, 3.65, 0.75], font=8.5)
para('**What the comparison shows.** Measured Aβ turnover happens in hours (≈650–1,600 yr⁻¹) '
     f'{c("Patterson2015")}, versus 0.5 yr⁻¹ in v1, so v1 compresses time and should be read as a qualitative, '
     f'decades-scale model. Some v1 choices are in range: f_act = 0.3 vs ≈0.5 from NLRP3 knockout data '
     f'{c("Heneka2013")}, and k_die = 0.1 yr⁻¹ vs 0.07 yr⁻¹ in a published AD model {c("HaoFriedman2016")}. '
     'Six rates have no published value at all and must be fitted or tested by sensitivity analysis.', size=10)

doc.add_heading('References', level=1)
for i, (_, doi, text) in enumerate(ps.REFERENCES, 1):
    rp = doc.add_paragraph()
    rp.paragraph_format.left_indent = Inches(0.35)
    rp.paragraph_format.first_line_indent = Inches(-0.35)
    rp.paragraph_format.space_after = Pt(3)
    r1 = rp.add_run(f'{i}.\t'); r1.font.size = Pt(9.5)
    r2 = rp.add_run(f'{text} https://doi.org/{doi}'); r2.font.size = Pt(9.5)
    rp.paragraph_format.tab_stops.add_tab_stop(Inches(0.35))
para('Citation details verified against CrossRef by DOI, November 17, 2026.', italic=True, color=GREY, size=9)

doc.save(out)
print('saved', out)
