"""Read-aloud scripts for Amyloid_Model_v2.pptx: exactly what to say on each slide.

Plain spoken language for a class audience with little background. [Square
brackets] are stage cues (where to point), not words to say. Combined with the
detailed background notes in slide_notes_v2.py.
"""

SCRIPTS = [
# 1. title
"""Hi everyone. We're Corbin Danos and Dason Stieg, and our project is a computer model of Alzheimer's disease.

Alzheimer's is the most common cause of dementia. One of its hallmarks is the build-up of plaques in the brain, made of a small protein fragment called amyloid-beta, or A-beta for short.

We built a model that follows one person from age 30 to 90 and tracks three things: how A-beta builds up in the brain, how the brain's immune cells react to it, which causes inflammation, and how that leads to neurons dying.

We built it in PySB, the modelling tool from class, and we checked it against real measurements from people.""",

# 2. approach
"""To build the model, we followed the six steps of building a systems model from the first lecture.

[Point left to right along the cards.] First, we collected what's already known, from 24 published studies. Second, we drew a diagram of every reaction. Third, we turned each reaction into code. Fourth, we ran the simulation. Fifth, we compared it with data from real people. And sixth, we estimated the numbers that nobody has measured directly.

[Point to the dark card.] The seventh step is using the model to make predictions, and finding out where it needs to improve.

You'll see a gold number in the corner of every slide from now on. That tells you which of these steps we're on.""",

# 3. what we know
"""Here's what we already know from studies in people.

[Point to the top-left card.] First, A-beta is turned over fast. About 15 percent of it is cleared and replaced every hour. This was measured with a method called SILK, where volunteers get a labelled amino acid and researchers track the labelled A-beta in their spinal fluid.

[Top-right card.] Second, that clearance slows down with age. By 80, people clear A-beta about 60 percent slower than at 30. That's the main reason it starts to build up.

[Bottom-left card.] Third, someone is called "amyloid-positive" when a brain scan, called a PET scan, shows enough plaque to cross a standard cutoff. Once that happens, it takes about 19 years for the plaque to level off.

[Bottom-right card.] And fourth, by age 90, 44 percent of people with completely normal memory are amyloid-positive. So having plaque is not the same as having dementia, and many people never get it at all.

[Point to the dark box.] That leaves four questions for our model: what sets the timing, how much inflammation matters, when treatment should start, and why only some people become amyloid-positive.""",

# 4. diagram
"""This is our model. Every arrow is a reaction with a number, R1 to R27, and each number matches one line of our code.

[Point to the pink area.] Starting at the top left: A-beta is made, that's R1, and it's cleared four ways: into the blood, into the spinal fluid, by enzymes, and by immune cells. All four slow down with age. Two A-beta molecules can stick together into a small clump called an oligomer. Oligomers are the most toxic form, and they turn into plaque. The key reaction is R9: the surface of plaque helps new oligomers form, so plaque makes more plaque.

[Point to the blue area.] Below that are microglia, the brain's immune cells. Plaque, oligomers, inflammatory signals and debris all switch them on. When they're switched on, they eat plaque, but they also release inflammatory signals called cytokines. [Point to the orange area.] And as they age, microglia wear out and stop clearing anything.

[Point to the green area.] On the right, oligomers stress neurons, cytokines make that stress worse, and stressed neurons can die. Dead neurons leave debris that switches on more microglia.

So there are two loops driving the disease: plaque making more plaque, and inflammation making more inflammation.""",

# 5. PySB
"""Each arrow in the diagram becomes one line of code, like these.

[Point to the first line.] For example, this line says A-beta is made at a fixed rate. [Point to the R9 line.] And this one says plaque helps two A-beta molecules form an oligomer, without being used up itself. The comment at the end of each line is the reaction number from the diagram, so the code and the picture match exactly.

[Point to the three cards.] In total, the model tracks 8 types of molecules and cells, using 26 rules. Everything is in real units, nanomolar and hours, so we can compare it directly with published measurements.

[Point to the chart.] The model has 35 numbers in it. 21 come straight from published studies or from the choice of units. 4 we fitted to human data, which is the next slide. And 10 we had to assume, because nobody has measured them. We flagged every one of those, and later we tested whether they actually matter.""",

# 6. calibration
"""Next, we checked the model against real people. Four numbers couldn't be measured, so we tuned them until the model matched five human measurements.

[Point to graph A.] This shows the plaque signal on a PET scan for one simulated person. It's flat until their 50s, then it rises and crosses the amyloid-positive line at 65. The diamonds are the real data we're matching.

[Point to graph F.] And this is their neurons, which start dropping steeply after they become amyloid-positive.

[Point to the table.] All five targets match. That includes the timing of the plaque rise from a long-term scanning study, how fast A-beta sticks onto plaque from SILK, and about 60 percent loss of the most vulnerable memory neurons ten years after positivity.

[Point to the dark box.] The most surprising result is this number: 5,000. Lab measurements of how fast A-beta clumps together are far too slow at the concentrations found in brain fluid. To match the data, clumping has to happen about 5,000 times faster in the brain. That suggests A-beta gets concentrated in small hotspots, for example on cell membranes. That's a prediction someone could test in the lab.""",

# 7. PyDREAM
"""One best fit doesn't tell you how confident you can be, so for step six we used PyDREAM, the Bayesian method from class.

Instead of finding one set of numbers, it finds all the sets that fit the data. It works with random walkers that keep trying new values and are more likely to keep the ones that fit better. We then simulated 300 of the sets it found, which is why these graphs show shaded bands instead of single lines.

[Point to the cards on the right.] These three numbers show it worked. The walkers agree with each other, which means the result has converged. The fitted numbers are tightly pinned down, within about a 2 to 3-fold range, even though we allowed a thousand-fold range.

[Point to graph E.] There's one trade-off: faster clumping with tougher neurons fits the data just as well as slower clumping with weaker neurons.

[Point to graph F.] And down here, you can see the benefit of a treatment started at 65 varies a lot between parameter sets. We'll come back to why in two slides.""",

# 8. sensitivity
"""Now, which parts of the model matter most? We used the same approach as the necroptosis case study from class: turn each rate down by 70 percent, or up 10 times, and see how much it changes the age at which half the vulnerable neurons are lost. Normally that's about 71.

[Point to the left graph.] Blue bars are turning a rate down, orange bars are turning it up. A bar to the right means neuron loss comes later. The biggest bars, at the top, are all about A-beta: how fast it's made, how fast it's cleared, and how easily it clumps. Making ten times more A-beta brings neuron loss about 40 years earlier. The inflammation settings don't even make this top-16 list. They shift neuron loss by three years at most.

[Point to the right graph.] On the right are knockouts and treatments. A 30 percent slower clearance, like what's measured in Alzheimer's patients, brings neuron loss 12 years earlier. Started at age 65, an antibody that clears plaque gives about 4 years, a drug that reduces A-beta production gives about 4 and a half, and an anti-inflammatory gives less than one.

So in our model, A-beta sets the clock, and inflammation only makes things a bit worse.""",

# 9. timing
"""All those treatments started at 65. So we asked: what if we start earlier, or later?

We took 200 of our parameter sets, ran each person untreated up to a chosen age, and then switched the treatment on for the rest of their life.

[Point to graph A.] Across the bottom is the age treatment starts, and up the side is how many years it delays neuron loss. Started at 40, the antibody delays it by about 16 years. Started at 65, only about 4. By 70, it does nothing.

[Point to graph B.] Here we line everyone up by the age they became amyloid-positive. For everyone, the benefit disappears about 5 years after that point.

[Point to graph C.] And this shows one person. The earlier the antibody starts, the further their curve moves to the right. But it delays neuron loss, it doesn't prevent it.

One more detail: before about age 63, the antibody works best, because clearing plaque early removes the seeds for new clumps. After that, reducing production works slightly better.

The take-away is that when you treat matters more than which drug you use. That's the logic behind testing these drugs in people before they have any symptoms.""",

# 10. SSA
"""Our next question was: why do only some people become amyloid-positive? First, we tested whether it's just chance.

In case study one, we saw identical cells die at different times purely because chemical reactions are random. So we ran our model with the Gillespie algorithm, which simulates individual molecules reacting at random.

[Point to graph A.] In a tiny volume, smaller than a single neuron, the runs spread out a little, but every single one still crosses the amyloid-positive line.

[Point to graph B.] In a slightly bigger volume, they're almost identical.

[Point to graph C.] This graph shows the randomness shrinking as the volume grows, exactly the way theory predicts. If we extend it to the size of one pixel on a PET scan, the difference between runs is about an hour.

So chance changes when it happens by a tiny amount, but never whether it happens. The real answer has to be differences between people.""",

# 11. population
"""So we gave every virtual person their own rates. Studies show people differ in how fast they make and clear A-beta, so each of our 1,000 virtual people got their own production rate and clearance rate.

We fitted how much people differ to a large study showing that 10 percent of people are amyloid-positive at 50, and 44 percent at 90.

[Point to graph A.] The model hits both of those points.

[Point to graph B.] Each line is one person. Some cross the line in their 40s, some in their 80s, and the grey ones never do.

[Point to graph C.] This map shows why. Across is how fast you make A-beta, and up is how fast you clear it. Above the black line, you never become positive. It's the balance that matters: making a lot of A-beta is fine if you also clear it fast.

[Point to the dark card.] The catch is that, to match the data, people have to differ by about 77 percent. That would mean young adults' A-beta levels vary almost 50-fold, which is probably far too much. So something else must also differ between people, and the best-known candidate is genetics.""",

# 12. APOE
"""The strongest genetic risk factor for Alzheimer's is a gene called APOE. It comes in three common versions, called epsilon 2, 3 and 4. Everyone has two copies. Epsilon 4 raises the risk, and epsilon 2 lowers it.

The same large study reported how early each combination becomes amyloid-positive: around age 40 for people with two copies of epsilon 4, and around 95 for people with epsilon 2 and epsilon 3.

We added these genetic groups to the model and tested three ideas: that APOE changes how fast A-beta is cleared, how easily it clumps, or both.

[Point to the table.] To compare them we used AIC, which scores how well a model fits but penalises it for having extra parameters. Lower is better. Clearance wins clearly. The clumping idea scores 12 points worse, and when we allowed both, the fit switched the clumping effect off.

[Point to graph A.] Adding APOE helps, but the fit still isn't good. For example, people with one copy of epsilon 4 become positive about 12 years too early in our model.

Our explanation is that in this model, becoming positive depends too steeply on A-beta levels, so any genetic difference separates groups too sharply.""",

# 13. limitations
"""This brings us to step seven: iterate. These are the four main things our model gets wrong, and how we'd fix each one.

[Point to the first row.] First, in real people the plaque signal levels off, but ours keeps rising. We'd fix that by adding a limit on how much plaque can build up.

[Second row.] Second, our model loses neurons too soon after amyloid positivity: about 4 years, when real people take 20 to 30 years to develop dementia. That's because part of our neuron data came from an inherited, faster form of Alzheimer's, so we'd re-calibrate using the common, late-onset form.

[Third row.] Third, the APOE pattern is off. We'd let each person's clearance decline at its own speed, and use more detailed genetic data.

[Fourth row.] And fourth, most of our inflammation numbers are assumed, so we'd want real measurements of immune activity over time.

We also didn't include tau, the other protein involved in Alzheimer's. That would be the next big addition.""",

# 14. conclusions
"""To wrap up, here are our four take-home messages.

[Point to 1.] One: A-beta turnover sets the clock. How fast it's made and cleared shifts neuron loss by decades, while inflammation only changes it by a few years.

[Point to 2.] Two: earlier is better. Treating at 40 buys about 16 years, at 65 about 4, and after 70 almost nothing.

[Point to 3.] Three: whether someone gets plaque isn't down to chance. It comes from real differences between people, and genetics like APOE only explains part of it.

[Point to 4.] And four: the model tells us what to measure next: how concentrated A-beta really is in the brain, how fast neurons are lost in typical Alzheimer's, and how A-beta clearance differs between genotypes.

All of our code and figures are on GitHub at the link shown. Thank you, and we're happy to take any questions.""",

# 15. references
"""[Leave this slide up during questions, or show it only if asked.]

These are the studies we cited during the talk. The numbers match the brackets on each slide, and the full list is in our code on GitHub.""",
]

assert len(SCRIPTS) == 15, len(SCRIPTS)
