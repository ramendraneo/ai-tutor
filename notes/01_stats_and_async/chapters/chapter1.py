"""
Chapter 1: Epistemology of Probability & Formal Mathematical Foundations
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter1():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 1", STYLES['SubsectionHeader']))
    story.append(Paragraph("Epistemology of Probability & Formal Foundations", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # 1.1 Frequentist vs Bayesian
    story.append(Paragraph("1.1 The Epistemology of Probability: Frequentist vs. Bayesian Paradigms", STYLES['SectionHeader']))
    story.append(Paragraph(
        "To engineer autonomous intelligent agents and design production machine learning systems, an engineer must first "
        "confront a foundational philosophical question: <i>What does a probability actually measure?</i> In 20th-century statistics, "
        "two distinct schools of thought emerged, each proposing a radically different interpretation of uncertainty.",
        STYLES['Body']
    ))
    
    story.append(Paragraph(
        "<b>The Frequentist Interpretation:</b> Under the frequentist paradigm (championed by Ronald Fisher, Jerzy Neyman, "
        "and Egon Pearson), the probability of an event represents the limit of its relative frequency in an infinitely large number "
        "of identical, independent, and repeatable trials. Formally, if an experiment is repeated $N$ times and event $A$ occurs "
        "$N_A$ times, the frequentist defines:",
        STYLES['Body']
    ))
    story.append(create_math_box("P(A) = \\lim_{N \\to \\infty} \\frac{N_A}{N}", "1.1"))
    story.append(Spacer(1, 4))
    
    story.append(Paragraph(
        "Under this dogma, parameters of nature (such as the true weight vector $\\mathbf{w}^*$ of an LLM or the true mean latency "
        "of an API endpoint) are fixed, deterministic constants. Because they are not random outcomes of repeatable experiments, "
        "a frequentist forbids assigning a probability distribution to a hypothesis or parameter. One cannot ask 'What is the probability "
        "that my agent tool will fail on the next query?' strictly speaking; one can only ask 'If I ran this identical environment an infinite "
        "number of times, what proportion of queries would fail?'",
        STYLES['Body']
    ))
    
    story.append(Paragraph(
        "<b>The Bayesian Interpretation:</b> In contrast, the Bayesian paradigm (pioneered by Thomas Bayes, Pierre-Simon Laplace, "
        "and mathematically formalized in modern times by Harold Jeffreys and E.T. Jaynes) defines probability as a <b>rational degree of belief</b> "
        "given incomplete information. Probability is epistemic—it measures an observer's state of knowledge rather than a physical property "
        "of the external system.",
        STYLES['Body']
    ))
    
    story.append(create_callout(
        "In modern Agentic AI and Large Language Models, the Bayesian view is non-negotiable. When an autonomous coding agent "
        "assesses whether an external compiler error was caused by a missing import (Hypothesis $H_1$) or a network failure ($H_2$), "
        "the agent cannot run an infinite sequence of identical universes. It must maintain an internal epistemic belief state "
        "$P(H | E)$ that updates dynamically upon receiving error traces $E$. Bayesian probability is the formal logic of reasoning under uncertainty.",
        title="Why AI Architects Must Think as Bayesians",
        kind="info"
    ))
    story.append(Spacer(1, 6))

    comparison_headers = ["Dimension", "Frequentist Paradigm", "Bayesian Paradigm"]
    comparison_data = [
        ["Definition of Probability", "Long-run relative frequency of repeatable events.", "Quantified degree of epistemic belief / uncertainty."],
        ["Parameters (Weights w)", "Fixed, non-random, unknowable true constants.", "Random variables possessing probability distributions."],
        ["Prior Knowledge", "Excluded from formal model; only data speaks.", "Explicitly encoded via prior distribution P(theta)."],
        ["Output of Inference", "Point estimates (MLE) + Confidence Intervals.", "Full posterior distribution P(theta | D)."],
        ["Confidence Interval", "95% of intervals across infinite repeats contain theta.", "95% Credible Interval: P(theta in [a,b] | D) = 0.95."]
    ]
    story.append(create_styled_table(comparison_headers, comparison_data, col_widths=[110, 197, 197]))
    story.append(Spacer(1, 10))

    # 1.2 Formal Sample Spaces & Sigma-Algebras
    story.append(Paragraph("1.2 Formal Measure Spaces: Sample Spaces, Events, & Sigma-Algebras", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Before probability can be computed, it must be grounded in measure theory. In introductory textbooks, probability is often "
        "taught naively over discrete outcomes. However, when dealing with continuous neural network parameter spaces $\\mathbb{R}^d$ "
        "or continuous latent diffusion spaces, naive set theory breaks down due to measure-theoretic paradoxes.",
        STYLES['Body']
    ))
    
    story.append(Paragraph(
        "A formal probabilistic model is defined by a <b>Probability Triple</b> $(\\Omega, \\mathcal{F}, P)$:",
        STYLES['Body']
    ))
    story.append(Paragraph("• <b>Sample Space ($\\Omega$):</b> The set of all possible fundamental outcomes $\\omega \\in \\Omega$ of a random phenomenon.", STYLES['Bullet']))
    story.append(Paragraph("• <b>Event Space ($\\mathcal{F}$):</b> A chosen family of subsets of $\\Omega$ representing all valid 'events' to which a probability can be consistently assigned.", STYLES['Bullet']))
    story.append(Paragraph("• <b>Probability Measure ($P$):</b> A function $P: \\mathcal{F} \\to [0, 1]$ mapping events to real values satisfying Kolmogorov's axioms.", STYLES['Bullet']))
    story.append(Spacer(1, 4))

    story.append(create_callout(
        "A collection of subsets $\\mathcal{F}$ of $\\Omega$ is called a <b>$\\sigma$-algebra</b> (sigma-field) if and only if it satisfies three structural conditions:<br/>"
        "1. <b>Non-emptiness:</b> $\\Omega \\in \\mathcal{F}$ (and consequently $\\emptyset \\in \\mathcal{F}$).<br/>"
        "2. <b>Closure under Complement:</b> If $A \\in \\mathcal{F}$, then its complement $A^c = \\Omega \\setminus A \\in \\mathcal{F}$.<br/>"
        "3. <b>Closure under Countable Unions:</b> If $A_1, A_2, A_3, \\dots \\in \\mathcal{F}$, then $\\bigcup_{i=1}^{\\infty} A_i \\in \\mathcal{F}$.",
        title="Definition: Sigma-Algebra",
        kind="theorem"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>The Vitali Paradox & Why We Cannot Measure Everything:</b> A natural question for an engineer is: <i>Why not simply "
        "set $\\mathcal{F} = \\mathcal{P}(\\Omega)$ (the power set of all possible subsets)?</i> In discrete finite spaces, this is valid. "
        "However, Giuseppe Vitali proved in 1905 that under the Axiom of Choice, it is mathematically impossible to assign a translation-invariant "
        "measure to <i>every</i> subset of the real line $\\mathbb{R}$ while satisfying countable additivity. There exist pathological 'non-measurable sets' "
        "(Vitali sets). Thus, for continuous spaces $\\mathbb{R}^d$, we restrict $\\mathcal{F}$ to the <b>Borel $\\sigma$-algebra</b> $\\mathcal{B}(\\mathbb{R}^d)$, "
        "which is the smallest $\\sigma$-algebra generated by all open intervals $(a, b)$. Every continuous function, neural network activation, and loss "
        "manifold is Borel-measurable.",
        STYLES['Body']
    ))
    story.append(Spacer(1, 8))

    # 1.3 Kolmogorov Axioms
    story.append(Paragraph("1.3 The Kolmogorov Axioms & Immediate Mathematical Theorems", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In 1933, Soviet mathematician Andrey Kolmogorov published <i>Foundations of the Theory of Probability</i>, transforming "
        "probability from an intuitive heuristic into a rigorous axiomatic branch of modern mathematics. Every law of probability, machine learning, "
        "and Bayesian inference is derived strictly from three axioms.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "Let $\\Omega$ be the sample space and $\\mathcal{F}$ be its associated $\\sigma$-algebra. A function $P: \\mathcal{F} \\to \\mathbb{R}$ is a valid probability measure if:<br/>"
        "<b>Axiom 1 (Non-negativity):</b> For every event $A \\in \\mathcal{F}$, $P(A) \\ge 0$.<br/>"
        "<b>Axiom 2 (Unitarity / Normalization):</b> $P(\\Omega) = 1$.<br/>"
        "<b>Axiom 3 (Countable Additivity / $\\sigma$-Additivity):</b> If $E_1, E_2, E_3, \\dots$ is a countable sequence of pairwise mutually disjoint events "
        "(i.e., $E_i \\cap E_j = \\emptyset$ for all $i \\ne j$), then:<br/>"
        "<font face='Courier-Bold'>P(\\bigcup_{i=1}^{\\infty} E_i) = \\sum_{i=1}^{\\infty} P(E_i)</font>",
        title="Kolmogorov's Three Axioms of Probability",
        kind="theorem"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Fundamental Derived Theorems:</b> From these three axioms alone, we derive the core operational rules:", STYLES['SubsectionHeader']))
    story.append(Paragraph("<b>1. Probability of the Empty Set:</b> $P(\\emptyset) = 0$.<br/>"
                           "<i>Proof:</i> $\\Omega = \\Omega \\cup \\emptyset \\cup \\emptyset \\dots$ with disjoint sets. By Axiom 3, $P(\\Omega) = P(\\Omega) + P(\\emptyset)$, yielding $P(\\emptyset) = 0$.", STYLES['Bullet']))
    story.append(Paragraph("<b>2. The Complement Rule:</b> $P(A^c) = 1 - P(A)$.<br/>"
                           "<i>Proof:</i> Since $A \\cup A^c = \\Omega$ and $A \\cap A^c = \\emptyset$, Axiom 2 and 3 require $P(A) + P(A^c) = P(\\Omega) = 1$.", STYLES['Bullet']))
    story.append(Paragraph("<b>3. Monotonicity:</b> If $A \\subseteq B$, then $P(A) \\le P(B)$.<br/>"
                           "<i>Proof:</i> Decompose $B = A \\cup (B \\setminus A)$ where $A$ and $(B \\setminus A)$ are disjoint. Thus $P(B) = P(A) + P(B \\setminus A)$. By Axiom 1, $P(B \\setminus A) \\ge 0$, hence $P(B) \\ge P(A)$.", STYLES['Bullet']))
    story.append(Paragraph("<b>4. Inclusion-Exclusion Principle (Finite Additivity for Arbitrary Sets):</b><br/>"
                           "<font face='Courier-Bold'>P(A \\cup B) = P(A) + P(B) - P(A \\cap B)</font><br/>"
                           "For three arbitrary events $A, B, C$:<br/>"
                           "<font face='Courier-Bold'>P(A \\cup B \\cup C) = P(A) + P(B) + P(C) - P(A \\cap B) - P(A \\cap C) - P(B \\cap C) + P(A \\cap B \\cap C)</font>", STYLES['Bullet']))
    story.append(Paragraph("<b>5. Boole's Inequality (The Union Bound):</b> For any arbitrary countable sequence of events $A_1, A_2, \\dots$ (disjoint or not):<br/>"
                           "<font face='Courier-Bold'>P(\\bigcup_{i=1}^{\\infty} A_i) \\le \\sum_{i=1}^{\\infty} P(A_i)</font><br/>"
                           "<i>ML Significance:</i> The Union Bound is widely used in PAC learning and generalization bounds to bound the probability that <i>at least one</i> hypothesis in a finite class makes an empirical error.", STYLES['Bullet']))
    story.append(Spacer(1, 8))

    # 1.4 Random Variables
    story.append(Paragraph("1.4 Random Variables: Discrete vs. Continuous Mechanics", STYLES['SectionHeader']))
    story.append(Paragraph(
        "A <b>Random Variable</b> $X$ is not a variable in the standard algebraic sense; it is a deterministic, measurable mapping "
        "from the abstract sample space to the real numbers: $X: \\Omega \\to \\mathbb{R}$. It assigns a quantifiable numerical outcome "
        "to each underlying event.",
        STYLES['Body']
    ))
    
    story.append(Paragraph(
        "<b>Cumulative Distribution Function (CDF):</b> The universal descriptor of any random variable $X$ (discrete, continuous, or mixed) "
        "is its CDF, defined as $F_X(x) = P(X \\le x)$. Every valid CDF satisfies three properties: (i) Non-decreasing: $x_1 \\le x_2 \\implies F_X(x_1) \\le F_X(x_2)$; "
        "(ii) Limits: $\\lim_{x \\to -\\infty} F_X(x) = 0$ and $\\lim_{x \\to \\infty} F_X(x) = 1$; (iii) Right-continuous: $\\lim_{h \\to 0^+} F_X(x + h) = F_X(x)$.",
        STYLES['Body']
    ))

    story.append(Paragraph(
        "<b>Discrete vs. Continuous Densities:</b>",
        STYLES['Body']
    ))
    story.append(Paragraph("• <b>Discrete RVs:</b> Take values in a countable set $\\mathcal{X}$. Characterized by a Probability Mass Function (PMF) $p_X(x) = P(X = x)$, where $\\sum_{x \\in \\mathcal{X}} p_X(x) = 1$.", STYLES['Bullet']))
    story.append(Paragraph("• <b>Continuous RVs:</b> Take values in an uncountable continuum. The probability of hitting any single exact real number is zero: $P(X = x_0) = 0$. Instead, probability is defined over intervals via a Probability Density Function (PDF) $f_X(x)$ such that $P(a \\le X \\le b) = \\int_a^b f_X(x) dx$.", STYLES['Bullet']))

    story.append(create_callout(
        "In deep learning and generative modeling (e.g., VAEs, Normalizing Flows), the PDF $f_X(x)$ can exceed 1! Unlike a discrete PMF where "
        "$0 \\le p(x) \\le 1$, a probability density can be arbitrarily large (e.g., a Gaussian $\\mathcal{N}(0, \\sigma^2)$ at $x=0$ has density "
        "$f(0) = 1/(\\sqrt{2\\pi}\\sigma) \\to \\infty$ as $\\sigma \\to 0$). Only the integral over the entire support is constrained to equal 1. "
        "Confusing density $f(x)$ with probability $P(X=x)$ is a classic interview disqualifier.",
        title="Density vs. Probability Trap",
        kind="warning"
    ))
    story.append(Spacer(1, 8))

    # 1.5 Expectations, Variance, Moments & Inequalities
    story.append(Paragraph("1.5 Expectations, Moments, and Fundamental Statistical Inequalities", STYLES['SectionHeader']))
    story.append(Paragraph(
        "The expected value of a random variable represents its center of mass. For discrete $X$, $E[X] = \\sum_x x p(x)$; "
        "for continuous $X$, $E[X] = \\int_{-\\infty}^\\infty x f_X(x) dx$.",
        STYLES['Body']
    ))
    
    story.append(Paragraph(
        "<b>Linearity of Expectation:</b> For <i>any</i> random variables $X_1, X_2, \\dots, X_n$ (regardless of whether they are independent or highly correlated) "
        "and constants $a_i, b$:",
        STYLES['Body']
    ))
    story.append(create_math_box("E\\left[\\sum_{i=1}^n a_i X_i + b\\right] = \\sum_{i=1}^n a_i E[X_i] + b", "1.2"))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>Variance & Covariance:</b> Variance quantifies the expected squared deviation from the mean: "
        "$\\text{Var}(X) = E[(X - E[X])^2] = E[X^2] - (E[X])^2$. For constants $a, b$, $\\text{Var}(aX + b) = a^2 \\text{Var}(X)$. "
        "The covariance between two random variables $X$ and $Y$ measures their joint linear variability: "
        "$\\text{Cov}(X, Y) = E[(X - E[X])(Y - E[Y])] = E[XY] - E[X]E[Y]$. If $X$ and $Y$ are independent, $\\text{Cov}(X,Y) = 0$ (the converse does not hold!).",
        STYLES['Body']
    ))

    ineq_headers = ["Inequality", "Mathematical Formulation", "Machine Learning & Agent Application"]
    ineq_data = [
        ["Markov's Inequality", "P(X >= a) <= E[X] / a  (for non-negative X, a > 0)", "Upper-bounds SLA latency breach probability given only mean latency."],
        ["Chebyshev's Inequality", "P(|X - mu| >= k*sigma) <= 1 / k^2", "Bounds tail anomalies without assuming Gaussian distribution (e.g. at least 75% within 2 sigma)."],
        ["Jensen's Inequality", "f(E[X]) <= E[f(X)]  (for convex function f)", "The foundational basis of the ELBO (Evidence Lower Bound) in VAEs and EM algorithms."],
        ["Cauchy-Schwarz", "(E[XY])^2 <= E[X^2] * E[Y^2]", "Guarantees that the Pearson correlation coefficient |rho| <= 1 in feature selection."]
    ]
    story.append(create_styled_table(ineq_headers, ineq_data, col_widths=[110, 197, 197]))
    story.append(Spacer(1, 10))

    story.append(create_callout(
        "<b>Derivation of Jensen's Inequality in AI:</b> Because $-\\log(z)$ is strictly convex, by Jensen's inequality we have:<br/>"
        "$\\log p(x) = \\log \\int q(z) \\frac{p(x, z)}{q(z)} dz \\ge \\int q(z) \\log \\frac{p(x, z)}{q(z)} dz = \\text{ELBO}(q)$.<br/>"
        "This single inequality is the entire engine of Variational Autoencoders (VAEs), Diffusion Models, and Expectation-Maximization (EM).",
        title="Why Jensen's Inequality Powers Generative AI",
        kind="theorem"
    ))
    
    story.append(PageBreak())
    return story
