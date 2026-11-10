"""
Chapter 4: Diagnostic Case Studies & Classical Statistical Paradoxes
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter4():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 4", STYLES['SubsectionHeader']))
    story.append(Paragraph("Diagnostic Case Studies & Classical Paradoxes", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # 4.1 The False Positive Paradox
    story.append(Paragraph("4.1 The False Positive Paradox (The Base Rate Fallacy)", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Human intuition consistently underestimates the staggering impact of prior probabilities (base rates). "
        "When an event is rare in the general population, even a diagnostic test with 99% laboratory accuracy will produce a result "
        "that is overwhelmingly likely to be a false positive.",
        STYLES['Body']
    ))
    
    story.append(create_callout(
        "<b>Rigorous Case Specification:</b><br/>"
        "• <b>Base Rate (Prevalence):</b> A rare disease affects 1 in 1,000 individuals: $P(D) = 0.001$, so $P(D^c) = 0.999$.<br/>"
        "• <b>Sensitivity (True Positive Rate):</b> The test correctly identifies 99% of sick patients: $P(+ \\mid D) = 0.99$.<br/>"
        "• <b>False Positive Rate:</b> The test falsely flags 5% of healthy individuals: $P(+ \\mid D^c) = 0.05$ (Specificity = 95%).<br/>"
        "A patient is selected at random from the population, tested, and receives a <b>POSITIVE</b> result. "
        "<i>What is the probability the patient actually has the disease?</i>",
        title="The Canonical Medical Screening Scenario",
        kind="info"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Step 1: Compute Total Evidence Probability $P(+)$ via Law of Total Probability:</b>",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "P(+) = P(+ \\mid D) P(D) + P(+ \\mid D^c) P(D^c) = (0.99)(0.001) + (0.05)(0.999) = 0.00099 + 0.04995 = 0.05094",
        "4.1"
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Step 2: Apply Bayes' Theorem to Find Posterior $P(D \\mid +)$:</b>",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "P(D \\mid +) = \\frac{P(+ \\mid D) P(D)}{P(+)} = \\frac{0.00099}{0.05094} \\approx 0.019434 \\approx \\mathbf{1.94\\%}",
        "4.2"
    ))
    story.append(Spacer(1, 4))

    story.append(create_callout(
        "<b>The Shocking Takeaway:</b> Despite testing positive on a test with 99% sensitivity, the patient has only a <b>1.94% chance</b> "
        "of actually having the disease! More than 98% of all positive test results are false alarms.<br/><br/>"
        "<b>Natural Frequency Representation (The 100,000 Person Cohort):</b><br/>"
        "• Out of 100,000 people, exactly 100 have the disease ($P(D)=0.001$), and 99,900 are healthy.<br/>"
        "• Among the 100 sick people, 99 test positive.<br/>"
        "• Among the 99,900 healthy people, 5% test positive: $0.05 \\times 99,900 = 4,995$ false positives!<br/>"
        "• Total positive tests = $99 + 4,995 = 5,094$. Truly diseased positives = $99 / 5,094 \\approx 1.94\\%$.",
        title="Why Intuition Fails: Natural Frequency Breakdown",
        kind="warning"
    ))
    story.append(Spacer(1, 8))

    story.append(Paragraph("<b>Sequential Updating: The Power of Independent Follow-Up Tests:</b>", STYLES['SubsectionHeader']))
    story.append(Paragraph(
        "What happens if the patient immediately takes a second, <i>conditionally independent</i> diagnostic test from a different lab "
        "and tests positive a second time? Because Bayesian updating is recursive, the posterior from Test 1 ($P(D) = 0.01943$) "
        "becomes the new prior for Test 2:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "P(D \\mid +_1, +_2) = \\frac{0.99 \\times 0.019434}{(0.99 \\times 0.019434) + (0.05 \\times 0.980566)} = \\frac{0.019240}{0.019240 + 0.049028} \\approx \\mathbf{28.18\\%}",
        "4.3"
    ))
    story.append(Paragraph(
        "If a third independent positive test is returned, the posterior leaps dramatically to <b>88.6%</b>. "
        "In production AI, this is why a single anomaly detector trigger should never halt an entire pipeline; "
        "instead, multi-sensor or multi-agent confirmation is mathematically mandatory.",
        STYLES['Body']
    ))
    story.append(Spacer(1, 8))

    # 4.2 The Prosecutor's Fallacy
    story.append(Paragraph("4.2 The Prosecutor's Fallacy & Flawed Forensic Independence", STYLES['SectionHeader']))
    story.append(Paragraph(
        "The <b>Prosecutor's Fallacy</b> occurs when one conflates the probability of evidence given innocence with the probability "
        "of innocence given evidence: $P(E \\mid I) \\ne P(I \\mid E)$. This mathematical error has resulted in tragic real-world wrongful convictions.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "<b>The Tragic Case of Sally Clark (1999):</b> A mother suffered the tragic sudden infant deaths (SIDS) of two consecutive babies. "
        "A medical witness testified that the chance of a single SIDS death was 1 in 8,543, and asserted that the probability of two consecutive "
        "deaths was $(1/8543)^2 \\approx 1 \\text{ in } 73 \\text{ million}$. The prosecutor argued to the jury: 'There is only a 1 in 73 million chance "
        "she is innocent.' She was convicted of murder.<br/><br/>"
        "<b>The Two Fatal Mathematical Errors:</b><br/>"
        "1. <b>Illegitimate Independence Assumption:</b> SIDS deaths within the same family share genetic and environmental predispositions. "
        "Assuming independence ($P(S_1 \\cap S_2) = P(S_1)P(S_2)$) was grossly invalid. The actual conditional probability $P(S_2 \\mid S_1)$ was dramatically higher.<br/>"
        "2. <b>The Base Rate of Double Murder:</b> Even if two SIDS deaths were 1 in 73 million, the prior probability of an ordinary mother committing "
        "double infanticide is also extraordinarily minuscule (roughly 1 in a billion). Comparing the two competing hypotheses under the odds form "
        "$\\frac{P(\\text{Double SIDS})}{P(\\text{Double Murder})}$ showed that double SIDS was vastly <i>more</i> probable than murder. Her conviction was later overturned.",
        title="Legal Case Study: Sally Clark & The Royal Statistical Society",
        kind="warning"
    ))
    story.append(Spacer(1, 8))

    # 4.3 Monty Hall Problem
    story.append(Paragraph("4.3 The Monty Hall Problem & The Principle of Maximum Surprise", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In the Monty Hall problem, a contestant faces three closed doors. Behind one door is a luxury car; behind the other two are goats. "
        "The contestant chooses Door 1. The host (Monty Hall), who knows what is behind each door, opens Door 3, revealing a goat, "
        "and asks: <i>'Do you want to switch to Door 2?'</i>",
        STYLES['Body']
    ))

    story.append(Paragraph(
        "Most people assume the remaining two doors now have a 50/50 chance. This is incorrect. Switching doubles your probability of winning to 2/3.",
        STYLES['Body']
    ))

    monty_headers = ["Hypothesis (Car Location)", "Prior P(C_i)", "Likelihood Monty Opens Door 3: P(O_3 | C_i)", "Joint P(C_i, O_3)", "Posterior P(C_i | O_3)"]
    monty_data = [
        ["C_1 (Car is behind Door 1)", "1/3", "1/2 (Monty randomly picks between Door 2 and 3)", "(1/3)*(1/2) = 1/6", "(1/6) / (1/2) = 1/3"],
        ["C_2 (Car is behind Door 2)", "1/3", "1.0 (Monty CANNOT open Door 1 or Door 2; forced to open 3)", "(1/3)*(1.0) = 1/3", "(1/3) / (1/2) = 2/3"],
        ["C_3 (Car is behind Door 3)", "1/3", "0.0 (Monty never reveals the car)", "(1/3)*(0.0) = 0", "0.0 / (1/2) = 0"]
    ]
    story.append(create_styled_table(monty_headers, monty_data, col_widths=[140, 70, 150, 74, 70]))
    story.append(Spacer(1, 6))

    story.append(create_callout(
        "<b>The Agent Protocol Insight:</b> The reason Door 2's probability rises to 2/3 is because of Monty's <i>constrained protocol</i>. "
        "If the car were behind Door 2, Monty had <i>zero choice</i>—he was compelled by the rules to open Door 3. His action of opening Door 3 carries "
        "<b>maximal diagnostic information</b> about Door 2.<br/>"
        "<i>The Ignorant Host Variant:</i> If Monty did not know where the car was, slipped, and accidentally opened Door 3 revealing a goat, "
        "the likelihood $P(O_3 \\mid C_1) = P(O_3 \\mid C_2) = 1/3$, and switching would have yielded exactly 50%. The likelihood function depends strictly "
        "on the generative protocol of the agent observing the world.",
        title="Protocol Dependency in Likelihood Functions",
        kind="info"
    ))
    story.append(Spacer(1, 8))

    # 4.4 Bertrand's Box & Simpson's Paradox
    story.append(Paragraph("4.4 Bertrand's Box & Simpson's Causal Paradox", STYLES['SectionHeader']))
    story.append(Paragraph(
        "<b>Bertrand's Box Paradox (1889):</b> Three identical closed boxes each contain two coins: Box 1 has 2 Gold coins (GG); "
        "Box 2 has 2 Silver coins (SS); Box 3 has 1 Gold and 1 Silver coin (GS). You select a box uniformly at random and draw one coin blind. "
        "It is Gold. <i>What is the probability that the other coin in that same box is also Gold?</i>",
        STYLES['Body']
    ))
    story.append(Paragraph(
        "A common naive answer is 1/2 (reasoning that Box 2 is eliminated, leaving Box 1 or Box 3). This is wrong. "
        "There are 3 total Gold coins in the experiment: Coin $G_{1a}$, Coin $G_{1b}$, and Coin $G_{3}$. "
        "Drawing a gold coin means you are looking at one of these 3 coins with equal probability. In 2 of those 3 cases, you drew from Box 1. "
        "Formally, by Bayes' rule: $P(GG \\mid G) = \\frac{1 \\times (1/3)}{1 \\times (1/3) + 0 + (1/2) \\times (1/3)} = \\frac{1/3}{1/2} = \\mathbf{2/3}$.",
        STYLES['Body']
    ))
    story.append(Spacer(1, 6))

    story.append(create_callout(
        "<b>Simpson's Paradox & The Causal Revolution:</b> Simpson's Paradox occurs when a statistical trend appears across separate sub-groups "
        "of data, but completely reverses when the groups are aggregated.<br/>"
        "In the famous UC Berkeley admissions study (1973), aggregate data showed male applicants had a significantly higher admission rate than female applicants. "
        "However, when partitioned by department, women were accepted at equal or higher rates in almost every individual department! "
        "The confounder was that women disproportionately applied to highly competitive departments with low overall acceptance rates.<br/>"
        "<i>AI Engineering Takeaway:</i> Conditioning on observational data $P(Y \\mid X)$ is fundamentally different from intervening in a system $P(Y \\mid \\text{do}(X))$. "
        "As an AI Lead, you must never mistake observational correlation for causal efficacy.",
        title="Simpson's Paradox & Observational vs. Interventional Inference",
        kind="warning"
    ))
    
    story.append(PageBreak())
    return story
