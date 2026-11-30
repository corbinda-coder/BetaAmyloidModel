"""Speaker notes for Amyloid_Model_v2.pptx: a read-aloud SCRIPT plus detailed BACKGROUND per slide.

Written for presenting to a class where many listeners have little background in
Alzheimer's biology or modelling: each note says what is on the slide, explains
the terms, gives the main point, and lists likely questions.

Used by make_slides_v2.py (when building the deck) and apply_notes_v2.py (to
update the notes in an existing, hand-edited deck without rebuilding it).
"""

BACKGROUND = [
# ------------------------------------------------------------------ 1. title
"""WHAT'S ON THIS SLIDE
The title of the project, our names, and (on the right) a small preview of the mechanistic diagram that we walk through on slide 4.

WHAT TO SAY
Alzheimer's disease is the most common cause of dementia. One of its hallmarks is the build-up of "plaques" in the brain, made of a small protein fragment called amyloid-beta, written Aβ. Our project is a computer model of three things that happen over a person's lifetime: (1) how Aβ builds up, (2) how the brain's immune system reacts to it, which is called neuroinflammation, and (3) how this leads to the loss of neurons, called neurodegeneration.

KEY TERMS IN THE TITLE
• Amyloid-beta (Aβ): a short protein fragment that is cut from a larger protein on neurons (called APP). Healthy brains make and clear Aβ all the time. The problem starts when Aβ sticks to itself: first into small clumps called oligomers (these are the most toxic form), then into large deposits called plaques.
• "Calibrated": we did not just guess the numbers. We tuned and checked the model against real measurements from people.
• "Rule-based model": the model is written as a list of reactions ("rules"), using PySB, the Python modelling tool from this course.
• "Across the lifespan": we simulate a person from age 30 to 90.

THE TOOLS LISTED AT THE BOTTOM (each one is explained later)
• PySB + BioNetGen: the software we used to write and simulate the model.
• SILK, PET and neuropathology data: three kinds of human measurements we used to check the model (slides 3 and 6).
• PyDREAM ensembles: a way to measure how uncertain the model's numbers are (slide 7).
• Stochastic and population analysis: looking at randomness and at differences between people (slides 10 to 12).

TRANSITION
"Before the biology, here is how we built the model, step by step." """,

# ------------------------------------------------------------------ 2. approach
"""WHAT'S ON THIS SLIDE
Seven cards showing the steps we followed to build the model. Steps 1 to 6 are the "six steps" of building a systems model from Lecture 1; step 7 (dark card) is "predict and iterate". From here on, every slide has a gold circle in the top-left corner with the step number it belongs to, so you can always tell where we are in the process.

WALK THROUGH THE CARDS
1. List what we know: we read the literature and collected real numbers about how fast Aβ is made and cleared in people, how fast it clumps together in the lab, and how immune cells and neurons respond. In total we used 24 published sources.
2. Draw a diagram: before writing any code, we drew every species and every reaction, numbered R1 to R27 (slide 4).
3. Formalize: we turned each arrow in the diagram into a PySB "rule" (slide 5). Everything is in real units: concentrations in nanomolar (nM) and time in hours.
4. Simulate: the software turns the rules into a set of equations and solves them, from age 30 to 90.
5. Compare to data: we checked the simulation against five measurements from human studies, such as brain scans and spinal-fluid measurements (slide 6).
6. Estimate parameters: some numbers could not be measured directly, so we fitted them to the data, first as a single best fit and then with a Bayesian method (PyDREAM) that gives a range of plausible values (slide 7).
7. Predict and iterate: we used the model to ask questions (which processes matter most, when treatment should start, why only some people get plaques) and to find where the model needs improving.

THE LINE AT THE BOTTOM
These are methods from the course case studies:
• Knockdown/overexpression: lower a rate by 70% or raise it 10-fold, and see what changes.
• Time-to-event readout: one simple number to compare scenarios; here, the age when half the vulnerable neurons are lost.
• Gillespie SSA: a random (stochastic) simulation method.
• PyDREAM: Bayesian parameter estimation.

TRANSITION
"Step 1: what do we actually know about Aβ in people?" """,

# ------------------------------------------------------------------ 3. what we know
"""WHAT'S ON THIS SLIDE
Four numbers from human studies that anchor the model (left), and the four questions the model is built to answer (right).

THE FOUR NUMBERS
1. 0.147 per hour: the turnover rate of Aβ42 in young adults. It means about 15% of the brain's soluble Aβ is cleared and replaced every hour; its half-life is only about 4.7 hours. Aβ is not something that slowly piles up from birth: the brain makes and removes it constantly, and it only accumulates when clearance falls behind production.
   This was measured with SILK (stable isotope labelling kinetics). Volunteers receive an IV infusion of an amino acid tagged with a heavy, non-radioactive form of carbon. New Aβ made during the infusion carries the tag. Spinal fluid is sampled every hour for about a day and a half, and a mass spectrometer measures how fast tagged Aβ appears and disappears. That gives the production and clearance rates directly, in living people [19].
2. −60%: Aβ turnover falls by about 60% between age 30 and age 80 [3]. In other words, an 80-year-old clears Aβ only about 40% as fast as a 30-year-old. This age-related slowing is the main reason Aβ starts to build up later in life, and it is built into the model.
3. About 19 years: how long it takes, after a person becomes "amyloid-positive", for their plaque signal on PET scans to reach a plateau. This comes from AIBL, an Australian study that scanned the same people repeatedly over many years [21].
   AMYLOID-POSITIVE: someone is amyloid-positive when a scan shows enough plaque in the brain to cross a standard cutoff. The scan is an amyloid PET scan: a tracer that sticks to plaque is injected, and the signal in the brain's outer layer (cortex) is divided by the signal in a region that has almost no plaque. That ratio is called SUVR. About 1.1 means essentially no plaque; 1.5 or more counts as amyloid-positive.
4. 44%: the share of cognitively normal 90-year-olds who are amyloid-positive [23]. This comes from a large meta-analysis that pooled data from 55 studies. At age 50 the figure is 10%. Two important points: being amyloid-positive is NOT the same as having dementia (these people had normal memory and thinking), and many people never become positive at all.

THE FOUR QUESTIONS (right)
• What sets the timing of plaque build-up and neuron loss?
• How much do inflammation and the brain's immune cells (microglia) matter?
• When does a treatment have to start to help?
• Why do only some people become amyloid-positive?
We come back to each of these in the results.

TRANSITION
"Step 2 is the diagram: how these pieces fit together." """,

# ------------------------------------------------------------------ 4. diagram
"""WHAT'S ON THIS SLIDE
The mechanistic diagram of the whole model (left) and a summary of its five parts (right). Every arrow has a reaction number, R1 to R27, and each number matches one rule in our code.

HOW TO READ THE DIAGRAM (legend at the bottom)
• Rounded boxes are the things being tracked: Aβ monomer (single molecules), Aβ oligomer (small clumps), plaque, microglia, cytokines, neurons and debris.
• Small coloured circles on a box show its state: for microglia, r = resting, a = activated, s = senescent (old and worn out); for neurons, h = healthy, st = stressed.
• Solid black arrows: one thing turns into another.
• Green dashed arrows: something speeds up a reaction without being used up (for example, cytokines speed up neuron stress).
• Purple dashed lines ending in a small open circle: microglia remove something by eating it (phagocytosis).
• ∅ (empty-set symbol): something is made from a source we do not model. Red ✕: something is removed or destroyed.
• Shaded backgrounds group the four modules: pink = amyloid, blue = microglia, orange = inflammation, green = neurons.

WALK THROUGH IT, TOP-LEFT TO RIGHT
1. Amyloid (pink), R1 to R12. R1: Aβ monomer is made (cut from the protein APP). It is cleared four ways: R2 across the blood-brain barrier into the blood, R3 drainage into spinal fluid, R4 breakdown by enzymes (neprilysin and IDE), and R5/R6 uptake by microglia. All four slow down with age. R7-8: two monomers can stick together into an oligomer, and the oligomer can fall apart again. R10: oligomers convert into plaque. R11: monomers add onto existing plaque, so it grows. R9 is the key positive feedback, called secondary nucleation: the surface of existing plaque helps new oligomers form, so the more plaque there is, the faster new toxic clumps appear. R12: activated microglia eat plaque.
2. Microglia (blue), R13 to R19. Microglia are the brain's resident immune cells; they patrol the brain and help clear up plaque and debris. They are switched from resting to activated (R13 to R16) by four signals: plaque, oligomers (through a receptor called TREM2), cytokines, and debris from dead neurons. Activation wears off within days (R17). With age, microglia become senescent (R18) and stop clearing anything; new microglia replace old ones over time (R19).
3. Inflammation (orange), R20 to R22. Activated microglia release cytokines (R20), which are inflammatory signalling molecules such as IL-1β and TNF-α. Senescent microglia leak a smaller amount (R21). Cytokines break down quickly (R22).
4. Neurons (green), R23 to R27. Oligomers stress healthy neurons (R23), and cytokines make that stress up to twice as strong. Stressed neurons can recover (R24) or die (R25). Dead neurons leave debris, which microglia clear (R26, R27).

THE BIG PICTURE: two feedback loops
• Amyloid loop: plaque makes more oligomers (R9), which make more plaque.
• Inflammation loop: debris from dying neurons activates microglia (R16), which release cytokines, which make neurons more stressed, which kills more neurons.

THE LINE AT THE BOTTOM
Where the main rates come from: production and turnover from SILK [19], the slowing with age [3], the split between clearance routes [20], aggregation rates from lab experiments [4, 5], and TREM2 binding [7].

TRANSITION
"Step 3: each of these arrows becomes a line of code." """,

# ------------------------------------------------------------------ 5. PySB
"""WHAT'S ON THIS SLIDE
Six real lines of our PySB code (dark box), three counts that summarise the model (cards), and a chart showing where the model's 35 numbers (parameters) come from.

HOW TO READ THE CODE
Each line is one "rule", in the form: Rule('name', reactants >> products, rate).
• '>>' means a one-way reaction; '|' means it can go both ways.
• None >> Ab() (R1) means Aβ is made from nothing we model, at rate J_prod.
• Ab() >> None (R2) means Aβ is removed, here by crossing the blood-brain barrier.
• Ab() + Ab() | Ao() (R7-8): two monomers join into an oligomer, and it can come apart again.
• Ab() + Ab() + Plq() >> Ao() + Plq() (R9): plaque helps two monomers form an oligomer, and the plaque itself is not used up. This is secondary nucleation, the positive feedback.
• Mg(s='rest') >> Mg(s='act') (R13): microglia have a "state" (s), and this rule switches them from resting to activated.
• The comment at the end of each line (# R1, # R2...) is the reaction number from the diagram, so anyone can check that the code and the diagram match.
BioNetGen, which runs behind PySB, reads these rules and automatically writes out all the equations, which are then solved numerically.

THE THREE CARDS
• 8 monomer types: the kinds of things tracked: Aβ monomer, oligomer, plaque, microglia, cytokines, neurons, debris, and a counter of dead neurons.
• 26 rules (R1 to R27): 26 rules give 27 reaction numbers because R7-8 is one reversible rule.
• nM · h, age 30 → 90: concentrations are in nanomolar and time is in hours, so every rate can be compared directly with published measurements. We simulate from age 30 to 90.

THE CHART: where the 35 parameters come from
• 21 (blue) come from published measurements, or are fixed by the choice of units. Example: the production rate is turnover × concentration = 0.147 per hour × 0.224 nM ≈ 0.033 nM per hour, both from SILK.
• 4 (gold) were "calibrated": fitted so that the model matches human data (next slide).
• 10 (grey) are assumed, meaning no published value exists. Each one is clearly flagged in the code, and the sensitivity analysis (slide 8) tests whether they matter.

WHY THIS MATTERS
A model is only as believable as its numbers. Recording the source of every value means anyone can see which results rest on measurements and which rest on guesses.

TRANSITION
"Steps 4 and 5: we run the model and compare it with real data." """,

# ------------------------------------------------------------------ 6. calibration
"""WHAT'S ON THIS SLIDE
The model's simulation of one person from age 30 to 90 (six graphs), the five human measurements we matched (table), and the most surprising number we found (dark box).

WHAT "CALIBRATION" MEANS
Four numbers in the model could not be measured directly. We adjusted them until the model matched real data, using "least squares": the computer tries values and keeps the ones that make the total squared difference between model and data as small as possible. The four are: how much faster aggregation is in the brain than in a test tube (f_enrich), how fast plaque grows, how plaque amount converts into the PET scan signal, and how fast stressed neurons die.

THE SIX GRAPHS (x-axis is age; the dotted vertical line marks when this person becomes amyloid-positive, at about 65; ◇ diamonds are the data targets)
• A, PET signal (SUVR): flat until the 50s, then rises and crosses 1.5 (amyloid-positive) at 65.
• B, soluble Aβ: monomer (blue) peaks then falls, because more of it gets locked into plaque. Oligomer (orange) keeps rising.
• C, Aβ deposition onto plaque: the fraction of soluble Aβ that sticks onto plaque each hour; it rises as plaque grows.
• D, microglia: resting microglia (blue) fall, activated (orange) rise once plaque appears, senescent (green) slowly decline.
• E, cytokines: inflammation rises with plaque and levels off.
• F, surviving vulnerable neurons: starts at 100% and falls steeply after amyloid positivity.

THE TABLE: the five targets, data vs model
• T1, amyloid-positive at 65: an assumed "reference individual", meaning a person on the Alzheimer's path, not an average person. Model: 64.9.
• T2, 12 years to go from SUVR 1.2 to 1.5 (AIBL study [21]). Model: 12.5 years.
• T3, PET signal of about 2.2 nineteen years after positivity (AIBL [21]). Model: 2.21.
• T4, Aβ deposition of 0.052 per hour in amyloid-positive people, measured with SILK [3]. Model: 0.052.
• T5, about 60% loss of vulnerable neurons 10 years after positivity. "Vulnerable neurons" are those in a memory region (layer II of the entorhinal cortex), which are among the first to die: about 60% are already gone in very mild Alzheimer's [18], roughly 10 years after amyloid starts rising [22]. Model: 60%.
All five match. As an extra check we did NOT fit: soluble Aβ in the model falls by about a third, which matches the roughly 30% lower Aβ42 measured in the spinal fluid of Alzheimer's patients.

THE DARK BOX: f_enrich ≈ 5,000
The rates at which Aβ sticks together were measured in test tubes, at concentrations much higher than in brain fluid (about 0.2 nM). At brain-fluid concentrations those rates are far too slow to make plaque within a lifetime. To match the human data, aggregation has to be about 5,000 times faster in the brain. Our interpretation: Aβ must be concentrated in small local hotspots, for example on cell membranes or inside small compartments in cells. This is a prediction of the model that could be tested experimentally.

TRANSITION
"One best fit doesn't tell us how certain these numbers are. That's step 6." """,

# ------------------------------------------------------------------ 7. PyDREAM
"""WHAT'S ON THIS SLIDE
The results of Bayesian calibration with PyDREAM (six panels), and three numbers that show it worked (cards).

THE IDEA, IN PLAIN TERMS
The last slide gave one "best" set of numbers. But several different sets may fit the data almost equally well. Bayesian calibration finds all the parameter sets that are consistent with the data, given how uncertain the data are. PyDREAM does this with "random walkers" (Markov chains): each walker repeatedly tries a new set of values and is more likely to keep it if it fits the data better. After thousands of steps, the places the walkers spent time make up the "posterior distribution", the range of believable values. We ran 5 walkers for 3,000 steps each, then simulated 300 parameter sets drawn from the result. That is why the graphs show bands instead of single lines.

THE SIX PANELS
• A to C: PET signal, oligomer and surviving neurons over age. The solid line is the median of the 300 simulations; the darker band holds the middle 50% and the lighter band 95%. The ◇ are the calibration targets.
• D: one "violin" per fitted parameter, showing its range relative to the best fit from the last slide. The y-axis limits are the full range we allowed (a 1,000-fold range). Narrow violins mean the data pin that parameter down well; all four are narrow.
• E: each dot is one parameter set. Aggregation enrichment (x) and neuron death rate (y) are strongly negatively correlated: more aggregation with slower-dying neurons fits the data just as well as less aggregation with faster-dying neurons. In other words, neuron-loss data alone can't tell "more toxic Aβ" from "more fragile neurons".
• F: the benefit of three treatments started at 65; each dot is one parameter set, the circle is the median and the line covers 95%. The treatments: an anti-amyloid antibody that helps clear plaque, +4.1 years (range 0 to 8.8); a BACE inhibitor that reduces Aβ production, +4.5 years (0.3 to 7.5); and an anti-inflammatory, +0.7 years. The wide ranges come back on slide 9.

THE THREE CARDS
• Gelman-Rubin ≤ 1.03: a standard check that the walkers agree with each other. Values below 1.2 mean the sampling has converged, i.e. run long enough to be trusted.
• 1.6 to 3.2×: how wide the 95% credible intervals are, for parameters we allowed to vary 1,000-fold. The data constrain them well.
• r = −0.83: the trade-off in panel E.

KEY POINT
The conclusions from the single fit hold up across all plausible parameter sets, and we can now put an uncertainty range on every prediction. For example, the age at 50% neuron loss is 70.9 years, with a 95% range of 65.3 to 75.6.

TRANSITION
"Now that we trust the model, which parts of it matter most?" """,

# ------------------------------------------------------------------ 8. sensitivity
"""WHAT'S ON THIS SLIDE
A sensitivity analysis (left graph) and a set of virtual knockouts and treatments (right graph). This follows the necroptosis case study from class.

HOW THE ANALYSIS WORKS
We change one parameter at a time and record one simple number: the age at which 50% of vulnerable neurons are lost. That is our version of "time to death" from the case study. Without any change, it is 70.8 years. Each parameter is either knocked down by 70% (multiplied by 0.3) or overexpressed 10-fold (multiplied by 10).

LEFT GRAPH: parameter sensitivity (the 16 most influential parameters)
• Each row is one parameter. In brackets is where its value came from: measured, derived, in vitro (lab), calibrated or assumed.
• Blue bar = effect of knocking it down; orange bar = effect of overexpressing it. Bars to the right mean neuron loss comes later (protective); bars to the left mean it comes earlier (harmful).
• The dashed line on the right means "not reached by age 90": the change protected neurons for the whole simulated life.
• The top rows are all about Aβ: J_prod (how fast Aβ is made), f_enrich (aggregation enrichment), k_ftr_young (how fast Aβ is cleared) and k2_vitro (secondary nucleation). Making 10 times more Aβ brings neuron loss about 40 years earlier; making 70% less pushes it beyond age 90.
• Inflammation and microglia parameters (activation, cytokines, senescence) are not in the top 16. Changing them shifts neuron loss by 3 years or less.

RIGHT GRAPH: knockouts and treatments (bars are years of change)
• TREM2 knockout (removing a microglial receptor that senses Aβ): no effect. The amount of oligomer in the model is far below the level TREM2 needs to bind (its measured binding constant, K_D, is 12.7 nM [7]). So either microglia see much higher local Aβ levels than the average, or TREM2 does something other than sense oligomers.
• NLRP3 knockout (removing an inflammatory sensor): +0.3 years.
• No microglial senescence: +2.4 years.
• AD clearance defect (30% slower clearance, as measured in Alzheimer's patients): 12 years EARLIER.
• Neprilysin −50% (halving an Aβ-degrading enzyme): 5 years earlier.
• Control (restart the simulation at 65 with no change): exactly 0, which confirms the treatment method itself doesn't introduce errors.
• Started at 65: anti-amyloid antibody (helps the immune system clear plaque) +4.0 years; BACE inhibitor (blocks the enzyme that cuts Aβ out of APP, cutting production by 30%) +4.5 years; anti-inflammatory +0.7; senolytic (a drug that removes senescent cells) +0.1.

KEY POINT
In this model, how fast Aβ is made and cleared sets the clock for neuron loss, shifting it by decades. Inflammation makes the damage worse, but it doesn't drive it. That's why treatments targeting amyloid outperform anti-inflammatory ones.

TRANSITION
"These treatments all started at 65. What if we start earlier or later?" """,

# ------------------------------------------------------------------ 9. timing
"""WHAT'S ON THIS SLIDE
What happens when the same three treatments start at different ages (three graphs), with the key numbers in the cards below. This is a model prediction.

HOW IT WAS DONE
For each of 200 parameter sets from the PyDREAM ensemble, we simulated a person untreated up to a chosen start age, then switched the treatment on for the rest of their life. We measured how many years it delayed 50% neuron loss, for start ages from 40 to 85.
• Anti-amyloid antibody: multiplies plaque clearance by 10. This is the idea behind the recently approved antibody drugs that remove plaque.
• BACE inhibitor: cuts Aβ production by 30%.
• Anti-inflammatory: cuts cytokine release by 70%.

PANEL A: benefit vs the age treatment starts
The x-axis is the start age; the y-axis is years of delay. Lines are medians and shaded bands hold the middle 50% of parameter sets. The grey vertical band marks the ages at which 95% of the parameter sets become amyloid-positive. Both amyloid drugs give 15 to 16 years of delay if started at 40, but the benefit falls steeply in the 50s and 60s and reaches zero by about 70. The anti-inflammatory gives at most about 1.3 years at any age.

PANEL B: the same data, measured from each person's own amyloid-positive age
Zero on the x-axis is the moment the person becomes amyloid-positive; negative numbers are years before. Lining people up this way shows that the benefit disappears about 5 years after positivity for everyone. This explains the wide ranges on slide 7: starting at 65 is early for some parameter sets and too late for others.

PANEL C: antibody start age, for one typical parameter set
The black curve is the untreated person's surviving neurons. Each blue curve starts the antibody at a different age (the dot marks the start: 50, 60, 65, 70, 80). The earlier it starts, the further the curve shifts right. But all the curves meet again around age 110, so treatment delays neuron loss rather than preventing it, because Aβ clearance keeps declining with age.

THE CARDS
• +16 years if the antibody starts at 40; +4 years at 65; 0 years at 70.
• About 63: the age when the two drugs swap rank. Before about 63, the antibody is better: removing plaque early removes the "seeds" that create new oligomers (secondary nucleation). After about 63, the BACE inhibitor is slightly better: by then the damage comes from soluble oligomers, and cutting production lowers them directly.

KEY POINT
Timing matters more than the choice of drug. Anti-amyloid treatment works best before or around amyloid positivity, and has little effect once neuron loss is under way. This is the reasoning behind testing anti-amyloid drugs in people who are amyloid-positive but have no symptoms yet. Note that the model was not fitted to clinical trial results.

TRANSITION
"Next question: why do only some people become amyloid-positive? First test: is it just chance?" """,

# ------------------------------------------------------------------ 10. SSA
"""WHAT'S ON THIS SLIDE
A stochastic (random) version of the model (graphs A and B), how its randomness changes with size (graph C), and three summary numbers.

THE IDEA
In Case Study 1 from class, genetically identical cells died at different times purely because of chance: chemical reactions are random events between individual molecules, and when only a few molecules are involved, that randomness matters. This is called intrinsic noise. We asked: could chance alone decide who becomes amyloid-positive?

HOW
The Gillespie algorithm (SSA, stochastic simulation algorithm) simulates one reaction event at a time, choosing randomly which reaction happens next and when, according to the rates. Our model is written in concentrations, so we first converted it to molecule counts inside a small volume. Ω (omega) is the number of molecules per nanomolar; the volume in cubic micrometres (µm³) is about Ω ÷ 0.602. Small Ω means few molecules and a lot of randomness; large Ω means many molecules and little randomness. We ran 40 random simulations at each of six sizes.

THE GRAPHS
• A, Ω = 1 (a volume of about 1.7 µm³, much smaller than one neuron's cell body): each thin blue line is one random run and the black line is the normal (deterministic) model. The runs scatter, but every single one crosses the amyloid-positive line, within a few years of each other.
• B, Ω = 100 (about 166 µm³): the runs already sit almost exactly on the black line.
• C: on log-log axes, how much the onset age varies between runs (y) as the volume grows (x). Blue is the age of amyloid positivity, orange the age of 50% neuron loss. The dashed line is the textbook expectation: randomness shrinks like one over the square root of the number of molecules. Our results follow it closely. Neuron loss is noisier because each small volume only contains a few "neurons".

THE CARDS
• 100%: every random run became amyloid-positive, even in the tiniest volume. Chance changes WHEN, never WHETHER.
• −0.46: the slope of graph C, very close to the theoretical −0.5.
• About 10⁻⁴ years: extending the trend to the size of one PET image voxel (a 2 mm cube) gives a spread of about an hour. A PET scan averages over billions of cubic micrometres, so this randomness is irrelevant at the scale where "amyloid-positive" is measured.

KEY POINT
Random molecular events average out. The difference between people who do and don't become amyloid-positive must come from real differences between them, such as their genes or how fast they make and clear Aβ. This is called extrinsic variability, and it is the next slide.

TRANSITION
"So let's give every virtual person their own rates." """,

# ------------------------------------------------------------------ 11. population
"""WHAT'S ON THIS SLIDE
A virtual population of 1,000 people who each have their own Aβ production and clearance rates (four graphs), fitted to real prevalence data (top card), with the main catch (dark card).

HOW IT WAS DONE
SILK studies measure Aβ production and clearance in individual people, and these rates vary from person to person. So each virtual person got their own random production rate and clearance rate. We fitted two population-level numbers to the Jansen 2015 data (10% amyloid-positive at age 50 and 44% at 90): how fast the typical person clears Aβ, and how much people differ from each other. Then we simulated 1,000 virtual people one by one.

THE FOUR GRAPHS
• A, share of the population: the blue line is the percentage who are amyloid-positive at each age, and it passes through both Jansen data points (◇ with error bars). The orange line is the percentage who have lost 50% of their vulnerable neurons.
• B, PET trajectories of 120 people: blue lines are people who become amyloid-positive by 90, grey lines people who stay negative. Some people cross the line in their 40s, some in their 80s, and many never do.
• C, who becomes amyloid-positive: x-axis is a person's production rate and y-axis their clearance rate, both relative to our reference individual (×1). The colour shows the age at which someone with those rates becomes positive (darker = younger). Above the black line, people never become positive before 90. Orange dots are virtual people; the star is the reference individual from the earlier slides. The boundary runs diagonally, which means it's mostly the BALANCE between production and clearance that matters: making a lot of Aβ is fine if you also clear it fast. The population straddles the boundary, which is why only some people become positive. The reference individual (positive at 65) sits on the higher-risk side of the typical person.
• D, when events happen: a histogram of the age at amyloid positivity (blue) and at 50% neuron loss (orange) across the 1,000 people.

THE CARDS
• Fit: 10.3% positive at 50 (data 10%) and 42.9% at 90 (data 44%).
• CV ≈ 77%: the coefficient of variation, standard deviation ÷ mean, is a measure of how much people differ. To match the data, production and clearance must vary by about 77% between people. That implies the amount of soluble Aβ in young adults would vary about 47-fold from person to person, which is probably far more variation than really exists.

KEY POINT
Differences in Aβ turnover CAN explain why only some people become amyloid-positive, but only if those differences are unrealistically large. So something else must also differ between people. The best-known candidate is the APOE gene, which is the next slide.

TRANSITION
"The strongest genetic risk factor for Alzheimer's is a gene called APOE." """,

# ------------------------------------------------------------------ 12. APOE
"""WHAT'S ON THIS SLIDE
A test of how the APOE gene could change Aβ handling (four graphs), a table comparing three hypotheses, and the key results.

BACKGROUND: APOE
APOE makes apolipoprotein E, a protein that carries fats and cholesterol in the brain and also interacts with Aβ. It comes in three common versions (alleles): ε2, ε3 and ε4. Everyone has two copies, which gives six combinations (genotypes) such as ε3/ε3 or ε3/ε4. ε3/ε3 is the most common. ε4 is the strongest known genetic risk factor for late-onset Alzheimer's; ε2 is protective. Jansen 2015 reported the age at which 15% of people with each genotype are amyloid-positive: about 40 for ε4/ε4, 50 for ε2/ε4, 55 for ε3/ε4, 65 for ε3/ε3 and 95 for ε2/ε3. These ages were our extra targets.

WHAT WE TESTED
We split the virtual population into genotype groups and tested three hypotheses about what APOE changes: (1) how fast Aβ is CLEARED; (2) how easily Aβ AGGREGATES (sticks together); (3) both. Each hypothesis was fitted to the same 7 data points: the overall prevalence at 50 and 90, plus the five genotype ages.

HOW TO READ THE TABLE
• χ² (chi-squared) measures how far the model is from the data, taking the data's uncertainty into account. Lower is better; for a good fit it should be roughly equal to the degrees of freedom (dof), the number in brackets (data points minus fitted parameters).
• ΔAIC compares models while penalising extra parameters, so a more complicated model doesn't win just by having more knobs to turn. Lower is better; a difference above 10 is usually read as strong evidence against the worse model.
• Clearance: χ² 26.6, ΔAIC 0, the best of the three. Aggregation: χ² 38.6, ΔAIC +12.1, clearly worse. Both: χ² 26.6, ΔAIC +4.0; given the choice, the fit set the aggregation effect to zero, so it collapses back to the clearance model.

THE FOUR GRAPHS
• A: for each genotype, Jansen's age at 15% positive (◇ with error bars) versus each hypothesis (coloured dots). No hypothesis gets ε3/ε4 right: all put it at about 44, instead of about 55.
• B: how much more common amyloid positivity is in ε4 carriers than non-carriers, at each age. This was not fitted; Jansen reports 2 to 3 times (grey band). The model gives 8 to 10 times at age 50, and only reaches 2 to 3 times after 80.
• C: share amyloid-positive by genotype under the best (clearance) model. ε4/ε4 (darkest) rises first and ε2 genotypes (lightest) last; ◇ are Jansen's 15% ages.
• D: the ΔAIC bars from the table, with χ² and the spread each model still needs.

KEY RESULTS
• Adding APOE lowers the person-to-person spread needed from 77% to 57%: it explains some of the variation, not all.
• The fitted effect: each ε4 copy cuts Aβ clearance to 0.41 times the ε3 rate.
• The fit is still poor. χ² of 26.6 on 3 degrees of freedom is far too high, ε3/ε4 comes about 12 years too early, and the carrier ratio is too high in midlife.

WHAT IT MEANS
Which Aβ rate APOE affects is not the main problem. In our model, the age of amyloid positivity depends very steeply on the amount of Aβ, so any genetic shift separates whole groups by decades. Real people overlap much more. Jansen's data also have an odd pattern that no simple per-copy effect can reproduce: ε2/ε4 turns positive earlier than ε3/ε4, even though ε2 is protective. Genotype frequencies were assumed (standard European values); changing them didn't change the conclusions.

TRANSITION
"These problems feed directly into step 7: what we'd change next." """,

# ------------------------------------------------------------------ 13. limitations
"""WHAT'S ON THIS SLIDE
The four main things the model gets wrong (left) and the planned fix for each (right). This is step 7, iterate: in modelling, finding where a model fails is a result in itself, because it shows what to change next.

1. PET keeps rising
• Problem: in real people, the PET plaque signal levels off at an SUVR of about 2.2 [21]. In the model it keeps rising, reaching 2.4 by age 90.
• Fix: add plaque saturation, a limit on how much plaque can accumulate (for example because space or binding sites run out). This would also make the age of positivity depend less steeply on Aβ, which should help with problem 3.

2. Neuron loss comes too soon
• Problem: the model loses half its vulnerable neurons about 4 years after amyloid positivity. Jansen estimates 20 to 30 years between becoming amyloid-positive and developing dementia [23].
• Why: our neuron-loss target came partly from people with inherited, early-onset Alzheimer's (the DIAN study), which progresses faster than the common late-onset form.
• Fix: re-calibrate the neuron part of the model with data from typical, late-onset ("sporadic") Alzheimer's.

3. APOE pattern
• Problem: ε3/ε4 becomes positive too early, and ε4 carriers are too over-represented in midlife (slide 12).
• Fix: let people differ in how fast their clearance declines with age, not just in their starting rates. Also use Jansen's full prevalence curves for each genotype as targets, instead of one age per genotype.

4. Thin data for inflammation
• Problem: 10 of the 35 parameters are assumed, mostly in the microglia and neuron parts. Part of the reason inflammation matters so little in the model may simply be that these parts are poorly constrained.
• Fix: use measurements of how cytokines and microglia change over time, and include more parameters in the Bayesian calibration.

NOT MODELLED (bottom line)
• Tau: a second protein that forms tangles inside neurons; it tracks memory loss more closely than amyloid does.
• Astrocytes: another type of support cell in the brain that also takes part in inflammation and Aβ clearance.
• Aβ40: a shorter, more abundant and less sticky form of Aβ; we model only Aβ42, the form that drives plaque.

KEY POINT
We chose to show these problems rather than hide them. Each one points to a specific measurement or change that would make the next version better.

TRANSITION
"To wrap up, four take-home messages." """,

# ------------------------------------------------------------------ 14. conclusions
"""WHAT'S ON THIS SLIDE
The four main conclusions of the project.

1. Aβ turnover sets the clock
The balance between how fast Aβ is made and how fast it is cleared decides when plaque appears and when neurons start dying, shifting that timing by decades (slide 8). Inflammation from microglia makes the damage worse but does not drive it in this model: changing it shifts neuron loss by 3 years or less.

2. Earlier is better
An anti-amyloid treatment started at 40 delays neuron loss by about 16 years; started at 65, about 4 years; started at 70, essentially none. The benefit disappears about 5 years after a person becomes amyloid-positive (slide 9). In practice this means treating before symptoms appear, which requires detecting amyloid early with PET scans or blood and spinal-fluid tests.

3. Variation is between people
Random molecular events average out completely at the scale of the brain (slide 10). Whether someone becomes amyloid-positive is decided by real differences between people. Differences in Aβ turnover can explain the population data, but only with a very large spread, and the APOE gene explains only part of it (slides 11 and 12).

4. The model tells us what to measure
The places where the model struggles point to experiments that would help most:
• How concentrated Aβ really is in local hotspots in the brain (the 5,000-fold enrichment from slide 6).
• How fast neurons are lost in typical, late-onset Alzheimer's.
• How fast people with different APOE genotypes clear Aβ.

CLOSING LINE
"All the code, figures and notes are on GitHub at the link shown. Thank you, and we're happy to take questions."

LIKELY QUESTIONS AND SHORT ANSWERS
• "Why not include tau?" It is a separate process with its own data; we kept the scope to amyloid, inflammation and neuron loss, and list tau as the next addition.
• "How do you know the model is right?" It matches five human measurements and one extra check it was not fitted to, and the Bayesian analysis shows the conclusions hold across all parameter sets that fit the data. We are also explicit about where it fails (slide 13).
• "What does amyloid-positive mean?" Enough plaque on a PET scan to cross a standard cutoff (SUVR 1.5). It is not the same as dementia.
• "Why does inflammation matter so little?" In our model cytokines only amplify the damage done by oligomers, and most inflammation parameters are not measured, so this conclusion is less certain than the amyloid results. """,

# ------------------------------------------------------------------ 15. references
"""WHAT'S ON THIS SLIDE
The references cited on the slides, in Nature citation style.

HOW THE NUMBERING WORKS
The numbers follow the model's full list of 24 sources, which is kept in the code (parameter_sources_v2.py), so the bracketed numbers on each slide, such as [19], match this list exactly. Only the references actually cited on the slides are shown here; that is why some numbers are skipped. Every reference was checked against its DOI.

WHAT EACH ONE WAS USED FOR
• [3] Patterson 2015: SILK measurements showing that Aβ turnover slows with age; also the deposition rate target (T4).
• [4] Michaels 2020 and [5] Cohen 2013: lab measurements of how fast Aβ42 forms oligomers and how plaque surfaces trigger new ones (secondary nucleation).
• [7] Zhao 2018: how strongly the microglial receptor TREM2 binds Aβ (used in the knockout analysis).
• [18] Gómez-Isla 1996: about 60% of a vulnerable group of memory neurons is already lost in very mild Alzheimer's.
• [19] Potter 2013: SILK measurements of Aβ42 production and turnover in young adults (the 0.147 per hour).
• [20] Roberts 2014: how Aβ clearance is split between the blood-brain barrier and spinal fluid.
• [21] Villemagne 2013 (AIBL): how the PET plaque signal changes over time in the same people.
• [22] Bateman 2012 (DIAN): the timeline of biomarker changes in inherited Alzheimer's.
• [23] Jansen 2015: how common amyloid positivity is by age and APOE genotype, in people without dementia.
• [24] Shockley 2018: the PyDREAM software for Bayesian calibration.

The full list, with DOIs, is in parameter_sources_v2.py in the GitHub repository.""",
]

assert len(BACKGROUND) == 15, len(BACKGROUND)

# What goes into PowerPoint: the read-aloud script (slide_scripts_v2.py) first,
# then the detailed background above for reference.
from slide_scripts_v2 import SCRIPTS

DIVIDER = '──────────────────────────────'
NOTES = [
    'SCRIPT (read aloud)\n\n' + script.strip()
    + '\n\n' + DIVIDER + '\nBACKGROUND (for reference, not to read aloud)\n\n' + background.strip()
    for script, background in zip(SCRIPTS, BACKGROUND)
]
