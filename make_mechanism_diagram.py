"""Mechanistic schematic of amyloid_model.py (v1), in the style of the course
case studies: species as rounded boxes with state badges, shaded compartments,
and every arrow labeled with the reaction number (R#) of its PySB rule.

Usage:  python make_mechanism_diagram.py [output path without extension]
Default output: amyloid_mechanism_v1b (.png and .pdf) in this folder.
"""
import sys
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Circle

out = sys.argv[1] if len(sys.argv) > 1 else 'amyloid_mechanism_v1b'

C = dict(
    ab='#B8473F', ab_bg='#F6DCDA',
    mg='#2F6DB0', mg_bg='#DCE8F5',
    cyt='#C9790A', cyt_bg='#FCEBD0',
    n='#3B8048', n_bg='#DDEEDD',
    ink='#222222', mod='#2A8A3A', cat='#5B4BA8', deg='#D62020', grey='#666666',
    box='#EEF3FA',
)
BADGE = {  # state badges, as in the necroptosis diagram's u / Ub / p / a / i
    'r': ('#8FA9D9', 'Resting'),
    'a': ('#5CB85C', 'Activated'),
    's': ('#A0A0A0', 'Senescent'),
    'h': ('#7FC97F', 'Healthy'),
    'st': ('#F0B23C', 'Stressed'),
}

fig, ax = plt.subplots(figsize=(18, 12.4))
ax.set_xlim(0, 120)
ax.set_ylim(0, 92)
ax.set_aspect('equal')
ax.axis('off')

# ------------------------------------------------------------- compartments
def panel(x, y, w, h, fc, ec, title, right=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=2.5',
                                fc=fc, ec='none', zorder=0))
    ax.text(x + w - 1.4 if right else x + 1.4, y + 1.3, title,
            ha='right' if right else 'left', va='bottom', fontsize=14,
            fontweight='bold', color=ec, zorder=1)

panel(2, 55, 79, 30, C['ab_bg'], C['ab'], 'Amyloid-β')
panel(2, 15, 55, 37, C['mg_bg'], C['mg'], 'Microglia')
panel(60, 15, 21, 37, C['cyt_bg'], C['cyt'], 'Inflammation')
panel(84, 15, 34, 70, C['n_bg'], C['n'], 'Neurons', right=True)

# ------------------------------------------------------------------ species
nodes = {}
def species(key, x, y, label, w=14, h=5.6, badge=None, ec=C['ink'], fc=None, sub=None):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h,
                                boxstyle='round,pad=0,rounding_size=2.6',
                                fc=fc or C['box'], ec=ec, lw=2.0, zorder=5))
    ax.text(x, y + (0.55 if sub else 0), label, ha='center', va='center', fontsize=14,
            color=C['ink'], zorder=6)
    if sub:
        ax.text(x, y - 1.6, sub, ha='center', va='center', fontsize=9, color=C['grey'], zorder=6)
    if badge:
        bc, _ = BADGE[badge]
        bx, by = x + w / 2 - 0.6, y + h / 2 - 0.2
        ax.add_patch(Circle((bx, by), 1.55, fc=bc, ec=C['ink'], lw=1.2, zorder=7))
        ax.text(bx, by, badge, ha='center', va='center', fontsize=10, zorder=8)
    nodes[key] = (x, y, w, h)

def L(k, dy=0): x, y, w, h = nodes[k]; return (x - w / 2, y + dy)
def R(k, dy=0): x, y, w, h = nodes[k]; return (x + w / 2, y + dy)
def T(k, dx=0): x, y, w, h = nodes[k]; return (x + dx, y + h / 2)
def B(k, dx=0): x, y, w, h = nodes[k]; return (x + dx, y - h / 2)

species('Abm', 20, 72, 'Aβ monomer')
species('Abo', 44, 72, 'Aβ oligomer', sub='soluble, toxic')
species('Plq', 67, 72, 'Plaque', w=12)
species('Mg_r', 14, 39, 'Microglia', badge='r')
species('Mg_a', 44, 39, 'Microglia', badge='a')
species('Mg_s', 14, 22.5, 'Microglia', badge='s')
species('Cyt', 70.5, 33, 'Cytokines', w=15, sub='IL-1β, TNF-α')
species('N_h', 101, 74, 'Neuron', badge='h')
species('N_st', 101, 50, 'Neuron', badge='st')
species('Deb', 101, 28, 'Debris', sub='DAMPs')

# ------------------------------------------------------------ drawing tools
def rlabel(x, y, text, color=C['ink'], ha='center', fs=11, bold=True):
    ax.text(x, y, text, ha=ha, va='center', fontsize=fs, color=color, zorder=9,
            fontweight='bold' if bold else 'normal',
            bbox=dict(fc='white', ec='none', alpha=0.8, pad=0.5, boxstyle='round,pad=0.15'))

def note(x, y, text, ha='left', color=C['grey'], fs=9.5):
    ax.text(x, y, text, ha=ha, va='center', fontsize=fs, color=color, zorder=9,
            style='italic')

def arrow(p, q, rad=0.0, color=C['ink'], lw=1.8, ls='-', head='-|>', z=3, both=False):
    style = '<|-|>' if both else head
    ax.add_patch(FancyArrowPatch(p, q, connectionstyle=f'arc3,rad={rad}', arrowstyle=style,
                                 mutation_scale=16, color=color, lw=lw, linestyle=ls,
                                 shrinkA=0, shrinkB=0, zorder=z))

def path(pts, color, lw=1.6, ls=(0, (4, 2.5)), head=True, end='arrow'):
    """Polyline whose last segment ends in an arrowhead (or an open circle)."""
    xs, ys = zip(*pts)
    if end == 'none':
        ax.plot(xs, ys, color=color, lw=lw, ls=ls, zorder=3)
        return
    ax.plot(xs[:-1], ys[:-1], color=color, lw=lw, ls=ls, zorder=3, solid_capstyle='round')
    if end == 'arrow':
        ax.add_patch(FancyArrowPatch(pts[-2], pts[-1], arrowstyle='-|>', mutation_scale=15,
                                     color=color, lw=lw, linestyle=ls, shrinkA=0, shrinkB=0,
                                     zorder=3))
    else:
        ax.plot(*zip(pts[-2], pts[-1]), color=color, lw=lw, ls=ls, zorder=3)
        ax.add_patch(Circle(pts[-1], 0.75, fc='white', ec=color, lw=lw, zorder=4))

def null(x, y):
    ax.text(x, y, '∅', ha='center', va='center', fontsize=20, color=C['deg'], zorder=6)

def degraded(x, y, s=1.3):
    ax.plot([x - s, x + s], [y - s, y + s], color=C['deg'], lw=3, zorder=6)
    ax.plot([x - s, x + s], [y + s, y - s], color=C['deg'], lw=3, zorder=6)

def hub(x, y, color):
    ax.add_patch(Circle((x, y), 0.8, fc=color, ec='white', lw=1.2, zorder=8))

# ===================================================== 1. Aβ module (R1–R6)
null(5.5, 72)
arrow((7.2, 72), L('Abm'))
rlabel(10.1, 74.3, 'R1')
note(10.1, 76.8, 'APP cleavage\n(β/γ-secretase)', ha='center', fs=8.5)

degraded(20, 82)
arrow(T('Abm'), (20, 80.4))
rlabel(17.3, 77.8, 'R2')
note(21.8, 82, 'neprilysin / IDE', fs=9)

arrow(R('Abm', 0.9), L('Abo', 0.9))
arrow(L('Abo', -0.9), R('Abm', -0.9))
rlabel(32, 74.4, 'R3-4')
note(32, 69.2, '2 monomers ⇌ 1', ha='center', fs=8.5)

arrow(R('Abo'), L('Plq'))
rlabel(55.5, 74.4, 'R5')
note(55.5, 69.6, 'nucleation', ha='center', fs=8.5)

# R6: templated growth, oligomer + plaque -> 2 plaque (autocatalytic loop)
arrow(R('Plq', 1.5), T('Plq', 3.5), rad=1.25, color=C['ink'])
rlabel(77.8, 75.2, 'R6')
note(74.4, 67.0, 'templated\ngrowth\n(+ oligomer)', fs=8.5)

# ============================================ 2. Microglial clearance (R7–R11)
# Each Aβ pool is removed (✕) by phagocytosis; dashed purple lines with open
# circles mark the microglial state that catalyses it (microglia not consumed).
CLR_Y = 60.0
for k, lab, lx in (('Abm', 'R7, R9', 24.6), ('Abo', 'R8, R10', 38.6), ('Plq', 'R11', 63.4)):
    x = nodes[k][0]
    degraded(x, CLR_Y - 1.6)
    arrow(B(k), (x, CLR_Y), color=C['ink'])
    rlabel(lx, 67.6, lab)

def bar(y, xs, color):
    for x in xs:
        ax.add_patch(Circle((x, y), 0.75, fc='white', ec=color, lw=1.6, zorder=7))

# resting microglia: monomer + oligomer, efficient (R7, R8)
path([T('Mg_r', 2.0), (16.0, 65.0), (44.0, 65.0)], C['cat'], end='none')
bar(65.0, (20, 44), C['cat'])
note(3.4, 66.6, 'resting: efficient uptake', fs=8.5, color=C['cat'])
# activated microglia: monomer + oligomer at 30% efficiency (R9, R10), plaque (R11)
path([T('Mg_a', 4.0), (48.0, 62.6), (20.0, 62.6)], C['cat'], end='none')
path([(48.0, 62.6), (67.0, 62.6)], C['cat'], end='none')
bar(62.6, (20, 44, 67), C['cat'])
note(48.8, 60.6, 'activated: Aβ uptake ×0.3,\nslow plaque uptake', fs=8.5, color=C['cat'])

# ================================== 3. Microglial state transitions (R12–R17)
arrow(R('Mg_r', 1.0), L('Mg_a', 1.0))
arrow(L('Mg_a', -1.0), R('Mg_r', -1.0))
rlabel(29, 36.3, 'R16')
note(29, 34.2, 'resolution', ha='center', fs=8.5)
arrow(B('Mg_r'), T('Mg_s'))
rlabel(11.3, 30.8, 'R17')
note(15.4, 30.8, 'aging', fs=8.5)

# activation: every stimulus feeds one bus that drives Resting -> Activated
HUB = (29, 40.0)
BUS = (29, 47.0)
hub(*HUB, C['mod'])
arrow(BUS, (HUB[0], HUB[1] + 0.9), color=C['mod'], lw=2.4)
rlabel(31.3, 43.6, 'R12–15', color=C['mod'])
note(31.3, 45.6, 'activation', fs=8.5, color=C['mod'])
ax.add_patch(Circle(BUS, 0.55, fc=C['mod'], ec='none', zorder=4))
path([B('Abo', -4.0), (40.0, 47.0)], C['mod'], end='none')
rlabel(40.0, 50.2, 'R12', color=C['mod'], fs=9.5)
path([B('Plq', 4.0), (71.0, 55.5), (58.5, 55.5), (58.5, 47.0)], C['mod'], end='none')
rlabel(58.5, 50.2, 'R13', color=C['mod'], fs=9.5)
path([T('Cyt', -4.5), (66.0, 47.0), BUS], C['mod'], end='none')
rlabel(66.0, 43.0, 'R14', color=C['mod'], fs=9.5)

# =========================================== 4. Cytokine module (R18–R20)
path([R('Mg_a', -1.4), L('Cyt', 2.2)], C['mod'])
rlabel(56.0, 37.5, 'R18', color=C['mod'], fs=10)
note(54.0, 35.4, 'secretion', fs=8.5, color=C['mod'])
path([R('Mg_s'), (48.0, 22.5), (63.0, 30.0)], C['mod'])
rlabel(34.0, 22.5, 'R19', color=C['mod'], fs=10)
note(34.0, 24.6, 'SASP (senescence secretion)', ha='center', fs=8.5, color=C['mod'])
degraded(70.5, 20.5)
arrow(B('Cyt'), (70.5, 22.2))
rlabel(73.6, 25.6, 'R20')

# ============================================== 5. Neuron module (R21–R26)
arrow(B('N_h', -2.5), T('N_st', -2.5))
arrow(T('N_st', 2.5), B('N_h', 2.5))
rlabel(106.2, 62, 'R23')
note(106.2, 59.8, 'recovery', ha='center', fs=8.5)
hub(98.5, 66.0, C['mod'])
hub(98.5, 58.0, C['mod'])
note(95.6, 62.0, 'stress', ha='right', fs=8.5)
# oligomer toxicity routed over the top of the Aβ panel
path([T('Abo', -2.0), (42.0, 83.0), (91.5, 83.0), (91.5, 66.0), (97.6, 66.0)], C['mod'])
rlabel(70.0, 83.0, 'R21  oligomer toxicity', color=C['mod'], fs=10)
# cytokine toxicity
path([R('Cyt', 1.0), (87.0, 34.0), (87.0, 58.0), (97.6, 58.0)], C['mod'])
rlabel(87.0, 44.0, 'R22', color=C['mod'], fs=10)
note(87.8, 40.4, 'cytokine\ntoxicity', ha='left', fs=8.5, color=C['mod'])

arrow(B('N_st'), T('Deb'))
rlabel(104.6, 39.0, 'R24')
note(102.6, 36.6, 'death\n(+1 to dead count)', fs=8.5)
degraded(114.0, 28.0)
arrow(R('Deb'), (112.4, 28.0))
rlabel(110.2, 30.4, 'R25-26', fs=10)
note(92.0, 21.5, 'R25 cleared by resting microglia\nR26 passive decay', fs=8.5)

# DAMP feedback: debris activates microglia (R15), routed under the panels
path([L('Deb'), (90.0, 28.0), (90.0, 11.5), (1.0, 11.5), (1.0, 47.0), BUS], C['mod'], lw=2.0,
     end='none')
rlabel(50.0, 11.5, 'R15  debris (DAMPs) activates microglia', color=C['mod'], fs=10)

# ------------------------------------------------------------ title, legend
ax.text(2, 90.6, 'Aβ accumulation, neuroinflammation and neurodegeneration: '
        'mechanistic schematic', fontsize=18, fontweight='bold', va='center')
ax.text(2, 87.6, 'PySB model amyloid_model.py (v1): 8 monomer types, 25 rules = 26 reactions '
        '(R3-4 reversible); R# tags each rule in the code. Time in years, normalized units.',
        fontsize=11, color=C['grey'], va='center')

LX, LY = 2, 6.3
def leg_arrow(x, y, kind, text):
    if kind == 'conv':
        arrow((x, y), (x + 5, y))
    elif kind == 'mod':
        path([(x, y), (x + 5, y)], C['mod'])
    elif kind == 'cat':
        path([(x, y), (x + 5, y)], C['cat'], end='circle')
    ax.text(x + 6.2, y, text, va='center', fontsize=10.5)

leg_arrow(LX, LY, 'conv', 'conversion / state change')
leg_arrow(LX, LY - 3.4, 'mod', 'stimulates (+), source not consumed')
leg_arrow(36, LY, 'cat', 'catalyses removal (phagocytosis)')
null(70.0, LY)
ax.text(72.0, LY, 'synthesis', va='center', fontsize=10.5)
degraded(84.0, LY, s=0.9)
ax.text(86.0, LY, 'degradation / clearance', va='center', fontsize=10.5)

for i, k in enumerate(['r', 'a', 's', 'h', 'st']):
    cx = 38.5 + i * 17.8
    cy = LY - 3.4
    c, name = BADGE[k]
    ax.add_patch(Circle((cx, cy), 1.2, fc=c, ec=C['ink'], lw=1.0, zorder=7))
    ax.text(cx, cy, k, ha='center', va='center', fontsize=8.5, zorder=8)
    ax.text(cx + 1.8, cy, name + (' microglia' if k in ('r', 'a', 's') else ' neuron'),
            va='center', fontsize=10.5)

fig.savefig(out + '.png', dpi=220, bbox_inches='tight', facecolor='white')
fig.savefig(out + '.pdf', bbox_inches='tight', facecolor='white')
print('saved', out + '.png/.pdf')
