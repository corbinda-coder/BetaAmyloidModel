"""
Beta-amyloid accumulation, neuroinflammation and neurodegeneration: v2 (PySB).

A mechanistic, literature-anchored rebuild of v1. Diagram: amyloid_mechanism_v2.png
(make_mechanism_diagram_v2.py). Each rule carries the reaction number (R#) used on
the diagram. Each parameter line says where its value comes from:
    [ref n]        measured or published value, reference n in parameter_sources_v2.py
    [derived]      arithmetic on published values (shown in the comment)
    [calibrated]   fitted by calibrate_v2.py to human calibration targets
    [assumed]      no published value; chosen and flagged for sensitivity analysis
    [units]        fixed by the choice of units (no biological content)

UNITS: Abeta species in nM (plaque in nM monomer-equivalents); time in HOURS;
microglia and neurons as fractions of their initial populations; cytokines and
debris in relative units defined below. The simulation starts at age 30
(time = 0) and runs to age 90.

Modules (as in PySB / Lopez et al. 2013, models decompose into modules):
  1. Abeta42 production and age-dependent clearance (R1-R6)
  2. Aggregation: oligomers and plaque (R7-R12)
  3. Microglial state changes (R13-R19)
  4. Cytokines (R20-R22)
  5. Neurons (R23-R27)
"""
from pysb import Model, Monomer, Parameter, Initial, Rule, Observable, Expression
from pysb.core import time

Model()

# =================================================================== monomers
Monomer('Ab')                                         # soluble Abeta42 monomer (nM)
Monomer('Ao')                                         # soluble Abeta42 oligomer (nM of oligomers; 2 monomers each)
Monomer('Plq')                                        # fibrillar plaque (nM monomer-equivalents)
Monomer('Mg', ['s'], {'s': ['rest', 'act', 'sen']})   # microglia: resting / activated / senescent
Monomer('Cyt')                                        # pro-inflammatory cytokines (relative units)
Monomer('N', ['s'], {'s': ['h', 'st']})               # neurons: healthy / stressed
Monomer('Deb')                                        # debris from dead neurons (fraction of neurons)
Monomer('Dead')                                       # cumulative neuron deaths (counter)

# ================================================================ parameters
HOURS_PER_YEAR = 8766.0
Parameter('age0', 30.0)            # [units] age at time 0 (years)
Parameter('h_per_yr', HOURS_PER_YEAR)  # [units]
Expression('age', age0 + time / h_per_yr)

# ---- 1. Abeta42 production and clearance
Parameter('Ab_young', 0.224)       # [ref 19] CSF Abeta42, young non-carriers (nM, IP-MS)
Parameter('k_ftr_young', 0.147)    # [ref 19] Abeta42 irreversible turnover, young (h^-1)
Parameter('ftr_ratio80', 0.402)    # [ref 3]  turnover at 80 / at 30 = 0.074 / 0.184
Parameter('f_bbb', 0.25)           # [ref 20] share of clearance across the blood-brain barrier
Parameter('f_csf', 0.25)           # [ref 20] share of clearance via CSF
Parameter('f_enz', 0.25)           # [assumed] half of the remaining 50% (neprilysin, IDE)
Parameter('f_mg', 0.25)            # [assumed] other half: microglial uptake
Parameter('f_act_clr', 0.5)        # [ref 8]  activated microglia phagocytose ~half as well (NLRP3)
# production balances young clearance: J = k_ftr_young x Ab_young = 0.147 x 0.224.
# Kept as its own parameter so production and clearance can be perturbed independently.
Parameter('J_prod', 0.032928)      # [derived, ref 19] Abeta42 production (nM/h)
# age-dependent clearance: linear decline from age 30 to 80 [ref 3], extended to 90
Parameter('age_ref', 30.0)         # [ref 3]  reference age of the young turnover value
Expression('g_age', 1 - (1 - ftr_ratio80) * (age - age_ref) / 50)
Expression('k_bbb', f_bbb * k_ftr_young * g_age)
Expression('k_csf', f_csf * k_ftr_young * g_age)
Expression('k_enz', f_enz * k_ftr_young * g_age)
Expression('k_mg_rest', f_mg * k_ftr_young * g_age)
Expression('k_mg_act', f_act_clr * f_mg * k_ftr_young * g_age)

# ---- 2. Aggregation
Parameter('kn_vitro', 1.08e-9)     # [ref 5]  primary nucleation 3e-4 M^-1 s^-1 -> nM^-1 h^-1 (in vitro)
Parameter('k2_vitro', 3.6e-11)     # [ref 5]  secondary nucleation 1e4 M^-2 s^-1 -> nM^-2 h^-1 (in vitro)
#                                    check: kn_vitro / k2_vitro = 30 nM, the critical fibril mass [ref 5]
Parameter('f_enrich', 4974.0)      # [calibrated] in vivo enrichment of aggregation vs in vitro (T1-T3)
Expression('k_olig', kn_vitro * f_enrich ** 2)
Expression('k_sec', k2_vitro * f_enrich ** 2)
Parameter('k_dis', 0.324)          # [ref 4]  oligomer dissociation (h^-1, in vitro)
Parameter('k_conv', 0.0324)        # [ref 4]  oligomer -> fibril conversion (h^-1, in vitro)
Parameter('k_grow', 3.771e-5)      # [calibrated] plaque growth by monomer addition (nM^-1 h^-1) (T4)
Parameter('k_clr_p', 2.88e-5)      # [ref 9]  plaque turnover, t1/2 2.75 yr (h^-1), at full activation

# ---- 3. Microglia
Parameter('k_act', 8.3e-3)         # [ref 10] max activation rate per stimulus, 0.2/day (h^-1)
Parameter('P_scale', 1812.0)       # [calibrated] plaque (nM-eq) per PET SUVR unit (T2-T3)
Parameter('SUVR0', 1.1)            # [assumed] non-specific PET signal with no plaque
Parameter('K_P', 725.0)            # [assumed] half-max plaque = load at SUVR 1.5 (0.4 x P_scale)
Parameter('K_O', 12.7)             # [ref 7]  TREM2 - oligomeric Abeta42 K_D (nM)
Parameter('K_C', 1.0)              # [units]  cytokine units: 1 = half-max effect
Parameter('K_D', 0.01)             # [assumed] debris giving half-max activation
Parameter('k_res', 0.018)          # [ref 11] resolution of activation, ~4-day t1/2 (h^-1)
Parameter('k_sen', 1.0e-5)         # [assumed] resting -> senescent (h^-1, ~9%/yr)
Parameter('k_turn', 3.2e-5)        # [ref 14] microglial renewal, 28%/yr (h^-1)

# ---- 4. Cytokines
Parameter('k_cyt_d', 2.31)         # [ref 12] cytokine (TNF-alpha) decay, 55.45/day (h^-1)
Parameter('k_cyt_a', 2.31)         # [units]  = k_cyt_d, so all-activated microglia sustain C = 1
Parameter('f_sasp', 0.3)           # [assumed] senescent secretion relative to activated
Expression('k_cyt_s', f_sasp * k_cyt_a)

# ---- 5. Neurons
Parameter('k_str', 0.042)          # [assumed] max stress rate, 1/day (h^-1)
Parameter('K_str', 5.0)            # [ref 16] lowest Abeta dimer dose impairing LTP (nM)
Parameter('a_C', 1.0)              # [assumed] max cytokine amplification of stress (x2)
Parameter('k_rec', 0.042)          # [assumed] recovery of stressed neurons, 1/day (h^-1)
Parameter('k_die', 2.860e-4)       # [calibrated] death of stressed neurons (h^-1) (T5); basal-death prior 7.9e-6 [ref 12]
Parameter('k_dcl', 2.5e-3)         # [ref 12] dead-neuron clearance by microglia, 0.06/day (h^-1)

# ---- Initial conditions (age 30)
Parameter('Mg_0', 1.0)             # [units] all microglia resting
Parameter('N_0', 1.0)              # [units] all neurons healthy
Initial(Ab(), Ab_young)
# microglia start at the healthy steady state of senescence (R18) vs renewal (R19)
Expression('Mg_sen_0', Mg_0 * k_sen / (k_sen + k_turn))
Expression('Mg_rest_0', Mg_0 - Mg_sen_0)
Initial(Mg(s='rest'), Mg_rest_0)
Initial(Mg(s='sen'), Mg_sen_0)
Initial(N(s='h'), N_0)

# =============================================================== observables
Observable('Ab_monomer', Ab())
Observable('Ab_oligomer', Ao())
Observable('Plaque', Plq())
Observable('Mg_rest', Mg(s='rest'))
Observable('Mg_act', Mg(s='act'))
Observable('Mg_sen', Mg(s='sen'))
Observable('Cytokine', Cyt())
Observable('Debris', Deb())
Observable('N_healthy', N(s='h'))
Observable('N_stressed', N(s='st'))
Observable('N_alive', N())
Observable('N_dead', Dead())

# stimulus-dependent rates (saturating) -------------------------------------
Expression('k_act_P', k_act * Plaque / (Plaque + K_P))
Expression('k_act_O', k_act * Ab_oligomer / (Ab_oligomer + K_O))
Expression('k_act_C', k_act * Cytokine / (Cytokine + K_C))
Expression('k_act_D', k_act * Debris / (Debris + K_D))
Expression('k_stress', k_str * Ab_oligomer / (Ab_oligomer + K_str)
           * (1 + a_C * Cytokine / (Cytokine + K_C)))

# readouts ------------------------------------------------------------------
Expression('SUVR', SUVR0 + Plaque / P_scale)               # amyloid PET readout
Expression('deposition_rate', k_grow * Plaque)             # per-monomer deposition (h^-1)

# ===================================================================== rules
# Reaction numbers (R#) match the v2 diagram.

# 1. Abeta42 production and clearance
Rule('Ab_production', None >> Ab(), J_prod)                            # R1  APP -> Abeta42
Rule('Ab_bbb_efflux', Ab() >> None, k_bbb)                             # R2  BBB efflux (LRP1)
Rule('Ab_csf_drainage', Ab() >> None, k_csf)                           # R3  CSF / glymphatic
Rule('Ab_enzymatic', Ab() >> None, k_enz)                              # R4  neprilysin, IDE
Rule('Ab_uptake_rest', Mg(s='rest') + Ab() >> Mg(s='rest'), k_mg_rest)  # R5  resting microglia
Rule('Ab_uptake_act', Mg(s='act') + Ab() >> Mg(s='act'), k_mg_act)      # R6  activated microglia

# 2. Aggregation
Rule('primary_nucleation', Ab() + Ab() | Ao(), k_olig, k_dis)          # R7-8  2 Ab <-> Ao
Rule('secondary_nucleation', Ab() + Ab() + Plq() >> Ao() + Plq(), k_sec)  # R9  plaque-catalysed
Rule('oligomer_conversion', Ao() >> Plq() + Plq(), k_conv)             # R10 Ao -> fibril
Rule('plaque_growth', Ab() + Plq() >> Plq() + Plq(), k_grow)           # R11 monomer deposition
Rule('plaque_clearance', Mg(s='act') + Plq() >> Mg(s='act'), k_clr_p)  # R12 phagocytosis

# 3. Microglial state changes
Rule('activation_by_plaque', Mg(s='rest') >> Mg(s='act'), k_act_P)     # R13 fibrillar Abeta (NLRP3)
Rule('activation_by_oligomer', Mg(s='rest') >> Mg(s='act'), k_act_O)   # R14 TREM2
Rule('activation_by_cytokine', Mg(s='rest') >> Mg(s='act'), k_act_C)   # R15 feedback
Rule('activation_by_debris', Mg(s='rest') >> Mg(s='act'), k_act_D)     # R16 DAMPs
Rule('resolution', Mg(s='act') >> Mg(s='rest'), k_res)                 # R17
Rule('senescence', Mg(s='rest') >> Mg(s='sen'), k_sen)                 # R18 aging
Rule('renewal', Mg(s='sen') >> Mg(s='rest'), k_turn)                   # R19 turnover

# 4. Cytokines
Rule('cytokine_by_activated', Mg(s='act') >> Mg(s='act') + Cyt(), k_cyt_a)  # R20
Rule('cytokine_by_senescent', Mg(s='sen') >> Mg(s='sen') + Cyt(), k_cyt_s)  # R21 SASP
Rule('cytokine_decay', Cyt() >> None, k_cyt_d)                              # R22

# 5. Neurons
Rule('neuron_stress', N(s='h') >> N(s='st'), k_stress)                 # R23 oligomers x cytokines
Rule('neuron_recovery', N(s='st') >> N(s='h'), k_rec)                  # R24
Rule('neuron_death', N(s='st') >> Deb() + Dead(), k_die)               # R25
Rule('debris_clear_rest', Mg(s='rest') + Deb() >> Mg(s='rest'), k_dcl)  # R26
Rule('debris_clear_act', Mg(s='act') + Deb() >> Mg(s='act'), k_dcl)    # R27
