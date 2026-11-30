"""Where every rate constant in amyloid_model.py (v1) comes from.

Single source of truth for the reference list and the per-parameter sourcing
used in the notes, the Word document and the code comments.

IMPORTANT: every v1 value is ASSUMED (illustrative, chosen by hand in normalized
units, time in years). None was taken from a paper. Each entry records the
closest published value so the reader can see how v1 compares, and which
measurement a calibrated v2 should use instead. Citation details were checked
against CrossRef by DOI on 2026-11-17.
"""

# Numbered in order of first use. Nature citation style.
REFERENCES = [
    ('Bateman2006', '10.1038/nm1438',
     'Bateman, R. J. et al. Human amyloid-β synthesis and clearance rates as measured in cerebrospinal '
     'fluid in vivo. Nat. Med. 12, 856–861 (2006).'),
    ('Mawuenyega2010', '10.1126/science.1197623',
     'Mawuenyega, K. G. et al. Decreased clearance of CNS β-amyloid in Alzheimer’s disease. '
     'Science 330, 1774 (2010).'),
    ('Patterson2015', '10.1002/ana.24454',
     'Patterson, B. W. et al. Age and amyloid effects on human central nervous system amyloid-beta kinetics. '
     'Ann. Neurol. 78, 439–453 (2015).'),
    ('Michaels2020', '10.1038/s41557-020-0452-1',
     'Michaels, T. C. T. et al. Dynamics of oligomer populations formed during the aggregation of '
     'Alzheimer’s Aβ42 peptide. Nat. Chem. 12, 445–451 (2020).'),
    ('Cohen2013', '10.1073/pnas.1218402110',
     'Cohen, S. I. A. et al. Proliferation of amyloid-β42 aggregates occurs through a secondary nucleation '
     'mechanism. Proc. Natl Acad. Sci. USA 110, 9758–9763 (2013).'),
    ('Mandrekar2009', '10.1523/JNEUROSCI.5572-08.2009',
     'Mandrekar, S. et al. Microglia mediate the clearance of soluble Aβ through fluid phase '
     'macropinocytosis. J. Neurosci. 29, 4252–4262 (2009).'),
    ('Zhao2018', '10.1016/j.neuron.2018.01.031',
     'Zhao, Y. et al. TREM2 is a receptor for β-amyloid that mediates microglial function. '
     'Neuron 97, 1023–1031.e7 (2018).'),
    ('Heneka2013', '10.1038/nature11729',
     'Heneka, M. T. et al. NLRP3 is activated in Alzheimer’s disease and contributes to pathology in '
     'APP/PS1 mice. Nature 493, 674–678 (2013).'),
    ('Madrasi2021', '10.1002/alz.12312',
     'Madrasi, K. et al. Systematic in silico analysis of clinically tested drugs for reducing amyloid-beta '
     'plaque accumulation in Alzheimer’s disease. Alzheimers Dement. 17, 1487–1498 (2021).'),
    ('Chamberland2024', '10.3389/fninf.2024.1348113',
     'Chamberland, É., Moravveji, S., Doyon, N. & Duchesne, S. A computational model of Alzheimer’s disease '
     'at the nano, micro, and macroscales. Front. Neuroinform. 18, 1348113 (2024).'),
    ('Proctor2013', '10.1371/journal.pone.0073631',
     'Proctor, C. J., Boche, D., Gray, D. A. & Nicoll, J. A. R. Investigating interventions in Alzheimer’s '
     'disease with computer simulation models. PLoS ONE 8, e73631 (2013).'),
    ('HaoFriedman2016', '10.1186/s12918-016-0348-2',
     'Hao, W. & Friedman, A. Mathematical model on Alzheimer’s disease. BMC Syst. Biol. 10, 108 (2016).'),
    ('Streit2009', '10.1007/s00401-009-0556-6',
     'Streit, W. J., Braak, H., Xue, Q.-S. & Bechmann, I. Dystrophic (senescent) rather than activated '
     'microglial cells are associated with tau pathology and likely precede neurodegeneration in '
     'Alzheimer’s disease. Acta Neuropathol. 118, 475–485 (2009).'),
    ('Reu2017', '10.1016/j.celrep.2017.07.004',
     'Réu, P. et al. The lifespan and turnover of microglia in the human brain. Cell Rep. 20, 779–784 (2017).'),
    ('Halle2008', '10.1038/ni.1636',
     'Halle, A. et al. The NALP3 inflammasome is involved in the innate immune response to amyloid-β. '
     'Nat. Immunol. 9, 857–865 (2008).'),
    ('Shankar2008', '10.1038/nm1782',
     'Shankar, G. M. et al. Amyloid-β protein dimers isolated directly from Alzheimer’s brains impair '
     'synaptic plasticity and memory. Nat. Med. 14, 837–842 (2008).'),
    ('Lambert1998', '10.1073/pnas.95.11.6448',
     'Lambert, M. P. et al. Diffusible, nonfibrillar ligands derived from Aβ1–42 are potent central nervous '
     'system neurotoxins. Proc. Natl Acad. Sci. USA 95, 6448–6453 (1998).'),
    ('GomezIsla1996', '10.1523/JNEUROSCI.16-14-04491.1996',
     'Gómez-Isla, T. et al. Profound loss of layer II entorhinal cortex neurons occurs in very mild '
     'Alzheimer’s disease. J. Neurosci. 16, 4491–4500 (1996).'),
]
REF_NUM = {key: i + 1 for i, (key, _, _) in enumerate(REFERENCES)}


def cite(*keys):
    """'[1, 2]'-style citation for the given reference keys."""
    return '[' + ', '.join(str(n) for n in sorted(REF_NUM[k] for k in keys)) + ']'


ASSUMED = 'Assumed (illustrative)'

# (R#, parameter, v1 value (/yr unless noted), basis of the v1 value,
#  closest published value, reference keys)
PARAMETERS = [
    ('R1', 'k_prod', '1.0', ASSUMED + '; sets the normalized Aβ scale',
     'Fractional Aβ synthesis 6.6–7.6 %/h in human CSF (stable-isotope labeling)',
     ('Bateman2006', 'Mawuenyega2010')),
    ('R2', 'k_deg', '0.5', ASSUMED,
     'Irreversible soluble-Aβ turnover 0.184 h⁻¹ (age 30) → 0.074 h⁻¹ (age 80), i.e. ≈650–1,600 yr⁻¹, '
     'human', ('Patterson2015',)),
    ('R3-4', 'k_olig / k_dis', '1.0 / 0.5', ASSUMED,
     'Oligomer dissociation 0.32 h⁻¹ (in vitro, 5 µM Aβ42); formation constant not determined',
     ('Michaels2020',)),
    ('R5', 'k_nuc', '0.02', ASSUMED,
     'Oligomer → fibril conversion 0.032 h⁻¹ (in vitro); primary nucleation √(k₊kₙ) = 30 M⁻¹ s⁻¹ (in vitro)',
     ('Michaels2020', 'Cohen2013')),
    ('R6', 'k_grow', '2.0', ASSUMED,
     'Fibril-catalysed secondary nucleation dominates; √(k₊k₂) = 2×10⁵ M⁻³ᐟ² s⁻¹ (in vitro)',
     ('Cohen2013',)),
    ('R7', 'k_clr_m', '5.0', ASSUMED,
     'No rate. Soluble Aβ uptake is non-saturable macropinocytosis, which supports a first-order term',
     ('Mandrekar2009',)),
    ('R8', 'k_clr_o', '2.0', ASSUMED,
     'No rate. TREM2 binds oligomeric Aβ42 (K_D = 12.7 nM) and mediates its uptake',
     ('Zhao2018',)),
    ('R9-10', 'f_act', '0.3 (fraction)', ASSUMED,
     'NLRP3 deletion roughly doubles microglial Aβ phagocytosis in APP/PS1 mice, implying ≈0.5',
     ('Heneka2013',)),
    ('R11', 'k_clr_p', '0.05', ASSUMED,
     'Plaque turnover half-life ≈2.75 yr (≈0.25 yr⁻¹), fitted in a human QSP model',
     ('Madrasi2021',)),
    ('R12', 'k_act_o', '2.0', ASSUMED,
     'No measured rate. Published models assume ≈20 %/day total glial activation',
     ('Chamberland2024',)),
    ('R13', 'k_act_p', '0.5', ASSUMED,
     'No measured rate. Plaque-driven glial activation is a model estimate',
     ('Proctor2013',)),
    ('R14', 'k_act_c', '1.0', ASSUMED,
     'No measured rate. Cytokine-dependent microglial state changes are estimated in published models',
     ('HaoFriedman2016',)),
    ('R15', 'k_act_d', '1.0', ASSUMED, 'No published rate found', ()),
    ('R16', 'k_res', '1.5', ASSUMED,
     'Activation resolves with ≈4-day half-life (0.018 h⁻¹ ≈ 160 yr⁻¹), model estimate',
     ('Proctor2013',)),
    ('R17', 'k_sen', '0.03', ASSUMED,
     'No rate. Dystrophic (senescent) microglia increase with age and AD; human microglia renew '
     '≈28 %/yr (renewal not in v1)', ('Streit2009', 'Reu2017')),
    ('R18', 'k_cyt_a', '1.0', ASSUMED,
     'No per-cell secretion rate. Fibrillar Aβ drives IL-1β release through the NLRP3 inflammasome',
     ('Halle2008',)),
    ('R19', 'k_cyt_s', '0.3', ASSUMED, 'No published rate found', ()),
    ('R20', 'k_cyt_d', '5.0', ASSUMED,
     'TNF-α decay 55.45 day⁻¹ (half-life ≈18 min) in a published AD model, inherited from non-brain '
     'models', ('HaoFriedman2016',)),
    ('R21', 'k_str_o', '0.5', ASSUMED,
     'No EC50. Aβ dimers impair synaptic plasticity at 5–100 nM; oligomers are neurotoxic at nM',
     ('Shankar2008', 'Lambert1998')),
    ('R22', 'k_str_c', '0.5', ASSUMED, 'No published rate found', ()),
    ('R23', 'k_rec', '1.0', ASSUMED, 'No published rate found', ()),
    ('R24', 'k_die', '0.1', ASSUMED,
     'Basal neuron death 1.9×10⁻⁴ day⁻¹ (≈0.07 yr⁻¹, model); ≈60% of entorhinal layer II neurons lost '
     'by very mild AD (human)', ('HaoFriedman2016', 'GomezIsla1996')),
    ('R25', 'k_dcl', '2.0', ASSUMED,
     'Dead-neuron clearance by microglia 0.06 day⁻¹ (≈22 yr⁻¹), model estimate',
     ('HaoFriedman2016',)),
    ('R26', 'k_ddeg', '0.5', ASSUMED, 'No published rate found', ()),
    ('—', 'Mg_0, N_0', '1.0, 1.0', 'Normalization: amounts are fractions of the initial cell pools',
     'Not applicable', ()),
]

if __name__ == '__main__':
    for r in PARAMETERS:
        print(r[0], r[1], r[2], '|', r[4], cite(*r[5]) if r[5] else '')
    print()
    for i, (_, doi, text) in enumerate(REFERENCES, 1):
        print(f'{i}. {text} https://doi.org/{doi}')
