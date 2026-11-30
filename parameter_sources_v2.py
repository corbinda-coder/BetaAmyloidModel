"""Where every parameter in amyloid_model_v2.py comes from.

Shares the project bibliography with parameter_sources.py (references 1-18) and
adds references 19-22. Citation details checked against CrossRef by DOI on
2026-11-17. Basis categories:
    measured     value read from the cited paper (human unless stated)
    in vitro     measured, but in test-tube / cell experiments
    model        value used or fitted in a published model
    derived      arithmetic on published values
    calibrated   fitted by calibrate_v2.py to the targets in CALIBRATION_TARGETS
    assumed      no published value; flagged for sensitivity analysis
    units        fixed by the choice of units
"""
from parameter_sources import REFERENCES as _V1_REFS

REFERENCES = list(_V1_REFS) + [
    ('Potter2013', '10.1126/scitranslmed.3005615',
     'Potter, R. et al. Increased in vivo amyloid-β42 production, exchange, and loss in presenilin mutation '
     'carriers. Sci. Transl. Med. 5, 189ra77 (2013).'),
    ('Roberts2014', '10.1002/ana.24270',
     'Roberts, K. F. et al. Amyloid-β efflux from the central nervous system into the plasma. '
     'Ann. Neurol. 76, 837–844 (2014).'),
    ('Villemagne2013', '10.1016/S1474-4422(13)70044-9',
     'Villemagne, V. L. et al. Amyloid β deposition, neurodegeneration, and cognitive decline in sporadic '
     'Alzheimer’s disease: a prospective cohort study. Lancet Neurol. 12, 357–367 (2013).'),
    ('Bateman2012', '10.1056/NEJMoa1202753',
     'Bateman, R. J. et al. Clinical and biomarker changes in dominantly inherited Alzheimer’s disease. '
     'N. Engl. J. Med. 367, 795–804 (2012).'),
    ('Jansen2015', '10.1001/jama.2015.4668',      # population target in population_v2.py
     'Jansen, W. J. et al. Prevalence of cerebral amyloid pathology in persons without dementia: '
     'a meta-analysis. JAMA 313, 1924–1938 (2015).'),
    ('Shockley2018', '10.1093/bioinformatics/btx626',   # method, dream_v2.py
     'Shockley, E. M., Vrugt, J. A. & Lopez, C. F. PyDREAM: high-dimensional parameter inference for '
     'biological models in Python. Bioinformatics 34, 695–697 (2018).'),
]
REF_NUM = {key: i + 1 for i, (key, _, _) in enumerate(REFERENCES)}


def cite(*keys):
    return '[' + ', '.join(str(n) for n in sorted(REF_NUM[k] for k in keys)) + ']'


# (R#, parameter, value, units, basis, what it is / how obtained, reference keys)
PARAMETERS = [
    # 1. Abeta42 production and clearance
    ('R1', 'Ab_young', '0.224', 'nM', 'measured',
     'CSF Aβ42 in young non-carriers (IP-MS); initial level and production scale', ('Potter2013',)),
    ('R1', 'k_ftr_young', '0.147', 'h⁻¹', 'measured',
     'Aβ42 irreversible turnover in young non-carriers', ('Potter2013',)),
    ('R1', 'J_prod', '0.033', 'nM h⁻¹', 'derived',
     'Production = k_ftr_young × Ab_young (steady state at age 30)', ('Potter2013',)),
    ('R2–R6', 'ftr_ratio80', '0.402', '—', 'derived',
     'Turnover falls with age: 0.074 h⁻¹ at 80 ÷ 0.184 h⁻¹ at 30; linear in age', ('Patterson2015',)),
    ('R2', 'f_bbb', '0.25', '—', 'measured',
     'Share of CNS Aβ clearance across the blood–brain barrier', ('Roberts2014',)),
    ('R3', 'f_csf', '0.25', '—', 'measured', 'Share of CNS Aβ clearance via CSF', ('Roberts2014',)),
    ('R4', 'f_enz', '0.25', '—', 'assumed',
     'Half of the remaining 50% (neprilysin, IDE); split not measured', ()),
    ('R5', 'f_mg', '0.25', '—', 'assumed',
     'Other half: microglial uptake (first-order, non-saturable uptake supports this form)', ('Mandrekar2009',)),
    ('R6', 'f_act_clr', '0.5', '—', 'measured',
     'Activated microglia phagocytose ≈half as well (NLRP3 deletion doubles uptake; mouse)', ('Heneka2013',)),
    # 2. Aggregation
    ('R7', 'kn_vitro', '1.08×10⁻⁹', 'nM⁻¹ h⁻¹', 'in vitro',
     'Primary nucleation 3×10⁻⁴ M⁻¹ s⁻¹ (Aβ42, 37 °C)', ('Cohen2013',)),
    ('R9', 'k2_vitro', '3.6×10⁻¹¹', 'nM⁻² h⁻¹', 'in vitro',
     'Secondary nucleation 1×10⁴ M⁻² s⁻¹; kn/k2 = 30 nM critical fibril mass', ('Cohen2013',)),
    ('R7, R9', 'f_enrich', '4,974', '—', 'calibrated',
     'In vivo enrichment of aggregation relative to in vitro (rates scale with f_enrich²)', ()),
    ('R8', 'k_dis', '0.324', 'h⁻¹', 'in vitro', 'Oligomer dissociation (5 µM Aβ42)', ('Michaels2020',)),
    ('R10', 'k_conv', '0.0324', 'h⁻¹', 'in vitro', 'Oligomer → fibril conversion', ('Michaels2020',)),
    ('R11', 'k_grow', '3.77×10⁻⁵', 'nM⁻¹ h⁻¹', 'calibrated',
     'Plaque growth by monomer addition; fitted so deposition = 0.052 h⁻¹ when amyloid-positive',
     ('Patterson2015',)),
    ('R12', 'k_clr_p', '2.88×10⁻⁵', 'h⁻¹', 'model',
     'Plaque turnover (t½ 2.75 yr), applied at full microglial activation', ('Madrasi2021',)),
    # 3. Microglia
    ('R13–R16', 'k_act', '8.3×10⁻³', 'h⁻¹', 'model',
     'Maximum activation rate per stimulus (0.2 day⁻¹, model assumption)', ('Chamberland2024',)),
    ('R13', 'K_P', '725', 'nM-eq', 'assumed', 'Half-max plaque = load at amyloid positivity (SUVR 1.5)', ()),
    ('R14', 'K_O', '12.7', 'nM', 'in vitro', 'TREM2 binding of oligomeric Aβ42 (K_D)', ('Zhao2018',)),
    ('R15', 'K_C', '1', 'rel.', 'units', 'Cytokine units defined so that 1 = half-max effect', ()),
    ('R16', 'K_D', '0.01', 'fraction', 'assumed', 'Debris giving half-max activation', ()),
    ('R17', 'k_res', '0.018', 'h⁻¹', 'model', 'Resolution of activation (≈4-day half-life)', ('Proctor2013',)),
    ('R18', 'k_sen', '1.0×10⁻⁵', 'h⁻¹', 'assumed',
     'Resting → senescent (≈9 %/yr); senescent microglia rise with age but no rate is published',
     ('Streit2009',)),
    ('R19', 'k_turn', '3.2×10⁻⁵', 'h⁻¹', 'measured', 'Human microglial renewal, 28 %/yr (¹⁴C dating)', ('Reu2017',)),
    # 4. Cytokines
    ('R20', 'k_cyt_a', '2.31', 'h⁻¹', 'units',
     'Set equal to decay so that all-activated microglia sustain cytokine = 1', ()),
    ('R21', 'f_sasp', '0.3', '—', 'assumed', 'Senescent secretion relative to activated', ()),
    ('R22', 'k_cyt_d', '2.31', 'h⁻¹', 'model',
     'TNF-α decay 55.45 day⁻¹ (inherited from non-brain models)', ('HaoFriedman2016',)),
    # 5. Neurons
    ('R23', 'k_str', '0.042', 'h⁻¹', 'assumed', 'Maximum stress rate (1 day⁻¹)', ()),
    ('R23', 'K_str', '5', 'nM', 'measured',
     'Lowest Aβ dimer dose that impaired synaptic plasticity (ex vivo)', ('Shankar2008',)),
    ('R23', 'a_C', '1', '—', 'assumed', 'Maximum cytokine amplification of oligomer stress (×2)', ()),
    ('R24', 'k_rec', '0.042', 'h⁻¹', 'assumed', 'Recovery of stressed neurons (1 day⁻¹)', ()),
    ('R25', 'k_die', '2.86×10⁻⁴', 'h⁻¹', 'calibrated',
     'Death of stressed neurons; fitted to ≈60% vulnerable-neuron loss 10 yr after amyloid positivity',
     ('GomezIsla1996', 'Bateman2012')),
    ('R26–R27', 'k_dcl', '2.5×10⁻³', 'h⁻¹', 'model', 'Dead-neuron clearance by microglia (0.06 day⁻¹)',
     ('HaoFriedman2016',)),
    # Readout
    ('PET', 'P_scale', '1,812', 'nM-eq / SUVR', 'calibrated', 'Plaque per PET SUVR unit', ('Villemagne2013',)),
    ('PET', 'SUVR0', '1.1', 'SUVR', 'assumed', 'Non-specific PET signal with no plaque', ()),
]

# (target, value, reference keys)
CALIBRATION_TARGETS = [
    ('T1  Amyloid PET positivity (SUVR 1.5) at age 65', 'reference individual (assumed)', ()),
    ('T2  Years from SUVR 1.2 to 1.5', '12.0 yr', ('Villemagne2013',)),
    ('T3  SUVR 19.2 yr after positivity', '≈2.2 (plateau)', ('Villemagne2013',)),
    ('T4  Aβ42 deposition rate when amyloid-positive', '0.052 h⁻¹', ('Patterson2015',)),
    ('T5  Vulnerable-neuron loss 10 yr after positivity', '≈60%', ('GomezIsla1996', 'Bateman2012')),
]

if __name__ == '__main__':
    from collections import Counter
    print(Counter(p[4] for p in PARAMETERS))
    for p in PARAMETERS:
        print(p[0], p[1], p[2], p[3], p[4], cite(*p[6]) if p[6] else '')
