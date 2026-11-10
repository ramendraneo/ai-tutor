"""
Chapter 3: Bayes' Theorem from First Principles
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter3():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 3", STYLES['SubsectionHeader']))
    story.append(Paragraph("Bayes' Theorem from First Principles & Sequential Learning", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # 3.1 The Algebraic Derivation & Geometric Intuition
    story.append(Paragraph("3.1 The Algebraic Derivation & Geometric Foundation", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Bayes' Theorem is not an arbitrary rule or external axiom; it is an unavoidable algebraic consequence of the symmetry "
        "of the joint probability intersection.",
        STYLES['Body']
    ))
    story.append(Paragraph(
        "Recall the definition of conditional probability for two events $H$ (Hypothesis) and $E$ (Evidence) where $P(E) > 0$ and $P(H) > 0$:",
        STYLES['Body']
    ))
    story.append(create_math_box("P(H \\cap E) = P(H \\mid E) P(E)", "3.1"))
    story.append(create_math_box("P(E \\cap H) = P(E \\mid H) P(H)", "3.2"))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Because set intersection is commutative ($H \\cap E = E \\cap H$), the two joint probabilities must be mathematically identical: "
        "$P(H \\mid E) P(E) = P(E \\mid H) P(H)$. Dividing both sides by $P(E)$ yields <b>Bayes' Theorem</b>:",
        STYLES['Body']
    ))
    story.append(create_math_box("P(H \\mid E) = \\frac{P(E \\mid H) P(H)}{P(E)}", "3.3"))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "By expanding the denominator using the Law of Total Probability over a mutually exclusive and exhaustive set of hypotheses "
        "$\\{H_1, H_2, \\dots, H_K\\}$, we obtain the fully computable expanded form:",
        STYLES['Body']
    ))
    story.append(create_math_box("P(H_i \\mid E) = \\frac{P(E \\mid H_i) P(H_i)}{\\sum_{j=1}^K P(E \\mid H_j) P(H_j)}", "3.4"))
    story.append(Spacer(1, 6))

    # 3.2 Anatomy of the Theorem
    story.append(Paragraph("3.2 Anatomy of the Theorem: The Four Pillars of Inference", STYLES['SectionHeader']))
    story.append(Paragraph(
        "To operationalize Bayes' Theorem, an AI engineer must understand the epistemic role of each of its four components:",
        STYLES['Body']
    ))

    story.append(Paragraph("• <b>1. The Prior Probability $P(H)$:</b> The quantified degree of belief in hypothesis $H$ <i>before</i> observing new evidence $E$. It encodes historical training data, domain knowledge, physics constraints, or regularizing inductive biases.", STYLES['Bullet']))
    story.append(Paragraph("• <b>2. The Likelihood $P(E \\mid H)$:</b> The generative probability that evidence $E$ would be observed <i>if hypothesis $H$ were true</i>. <b>Crucial distinction:</b> Likelihood is evaluated as a function of the hypothesis $H$ for fixed observed data $E$. It is <i>not</i> a probability distribution over $H$ and does not integrate to 1 over hypotheses.", STYLES['Bullet']))
    story.append(Paragraph("• <b>3. The Marginal Likelihood / Evidence $P(E)$:</b> The total probability of observing evidence $E$ averaged across all possible hypotheses: $P(E) = \\int p(E \\mid \\theta) p(\\theta) d\\theta$. It acts as a normalizing constant ensuring the posterior integrates to 1. In high-dimensional deep learning, this integral is computationally intractable, which directly motivates Variational Inference and Markov Chain Monte Carlo (MCMC).", STYLES['Bullet']))
    story.append(Paragraph("• <b>4. The Posterior Probability $P(H \\mid E)$:</b> The updated, rational degree of belief in hypothesis $H$ <i>after</i> assimilating evidence $E$.", STYLES['Bullet']))
    story.append(Spacer(1, 6))

    story.append(create_callout(
        "In optimization and classification, the marginal evidence $P(E)$ does not depend on the candidate hypothesis $H$. "
        "Therefore, we constantly write the proportional formulation:<br/>"
        "<font face='Courier-Bold'>Posterior \\propto Likelihood \\times Prior</font><br/>"
        "Maximum A Posteriori (MAP) estimation chooses $\\hat{H} = \\arg\\max_H [P(E \\mid H) P(H)] = \\arg\\max_H [\\log P(E \\mid H) + \\log P(H)]$. "
        "When the prior $P(H)$ is uniform (uninformative), the MAP estimator becomes identical to the Maximum Likelihood Estimator (MLE).",
        title="Proportional Form & The MLE/MAP Connection",
        kind="info"
    ))
    story.append(Spacer(1, 8))

    # 3.3 The Odds Form & Bayes Factors
    story.append(Paragraph("3.3 The Odds Form, Bayes Factors, & The Logit Connection", STYLES['SectionHeader']))
    story.append(Paragraph(
        "While probabilities range from $[0, 1]$, probabilities close to 0 or 1 become unintuitive and numerically unstable in float64 computation. "
        "Transforming to the <b>Odds scale</b> transforms Bayesian updates into linear multiplication, and transforming to <b>Log-Odds</b> transforms updates into simple addition.",
        STYLES['Body']
    ))

    story.append(Paragraph(
        "For an event $A$, the <b>Odds</b> in favor of $A$ are defined as the ratio of probability of occurrence to non-occurrence:",
        STYLES['Body']
    ))
    story.append(create_math_box("O(A) = \\frac{P(A)}{P(A^c)} = \\frac{P(A)}{1 - P(A)}", "3.5"))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Applying Bayes' Theorem to the ratio of two competing hypotheses $H_1$ and $H_2$ eliminates the marginal evidence $P(E)$ entirely:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "\\frac{P(H_1 \\mid E)}{P(H_2 \\mid E)} = \\left( \\frac{P(E \\mid H_1)}{P(E \\mid H_2)} \\right) \\times \\left( \\frac{P(H_1)}{P(H_2)} \\right)",
        "3.6"
    ))
    story.append(Spacer(1, 4))

    story.append(create_callout(
        "Equation 3.6 is the <b>Odds Form of Bayes' Rule</b>:<br/>"
        "<font face='Courier-Bold'>Posterior Odds = Bayes Factor (BF) \\times Prior Odds</font><br/>"
        "The <b>Bayes Factor</b> $BF_{12} = \\frac{P(E \\mid H_1)}{P(E \\mid H_2)}$ is the pure measure of how strongly the observed data favors $H_1$ over $H_2$.<br/>"
        "Taking the natural logarithm yields the <b>Additive Log-Odds Form</b>:<br/>"
        "<font face='Courier-Bold'>\\log(O_{post}) = \\log(BF) + \\log(O_{prior})</font><br/>"
        "In machine learning, $\\log(O(p)) = \\log\\frac{p}{1-p} = \\text{logit}(p)$. Every time an agent receives new evidence, it simply adds the log-likelihood ratio! "
        "The standard Logistic Sigmoid $\\sigma(z) = \\frac{1}{1 + e^{-z}}$ is nothing other than the mathematical inverse of this logit transformation.",
        title="Bayes Factor & The Logistic Sigmoid Derivation",
        kind="theorem"
    ))
    story.append(Spacer(1, 8))

    # 3.4 Conjugate Priors
    story.append(Paragraph("3.4 Conjugate Priors: Analytical Exactness in Closed Form", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In continuous Bayesian inference, computing the posterior distribution often requires integrating over continuous parameter spaces $\\theta$. "
        "A prior distribution $p(\\theta)$ is called a <b>conjugate prior</b> for a likelihood function $p(x \\mid \\theta)$ if the resulting posterior "
        "distribution $p(\\theta \\mid x)$ belongs to the <i>exact same probability distribution family</i> as the prior.",
        STYLES['Body']
    ))

    conjugate_headers = ["Likelihood Model", "Conjugate Prior", "Hyperparameters", "Posterior Update Rule (Closed Form)"]
    conjugate_data = [
        ["Bernoulli / Binomial\n(Coin flips, Binary CTR)", "Beta(alpha, beta)", "alpha = pseudo-successes\nbeta = pseudo-failures", "Beta(alpha + successes, beta + failures)\nPosterior Mean = (alpha + k) / (alpha + beta + n)"],
        ["Categorical / Multinomial\n(Token distribution, N-class)", "Dirichlet(alpha_1, ..., alpha_K)", "alpha_k = pseudo-counts per category", "Dirichlet(alpha_1 + c_1, ..., alpha_K + c_K)\nFoundational to Latent Dirichlet Allocation (LDA)"],
        ["Poisson\n(Server requests / minute)", "Gamma(alpha, beta)", "alpha = shape (events)\nbeta = rate (time/windows)", "Gamma(alpha + sum(x_i), beta + n)\nPosterior Mean = (alpha + sum x) / (beta + n)"],
        ["Gaussian (known variance sigma^2)\n(Continuous sensor stream)", "Gaussian N(mu_0, sigma_0^2)", "mu_0 = prior mean\nsigma_0^2 = prior variance", "Precision-weighted mean:\nmu_N = (mu_0/sigma_0^2 + n*x_bar/sigma^2) / (1/sigma_0^2 + n/sigma^2)\n1/sigma_N^2 = 1/sigma_0^2 + n/sigma^2"]
    ]
    story.append(create_styled_table(conjugate_headers, conjugate_data, col_widths=[110, 110, 120, 164]))
    story.append(Spacer(1, 8))

    story.append(create_callout(
        "<b>Pseudo-Count Intuition:</b> Conjugate priors reveal that prior knowledge can be interpreted as having observed "
        "'virtual' or 'pseudo' data points before the experiment begins. A prior of $\\text{Beta}(10, 10)$ represents the belief of someone who has "
        "already seen 10 clicks and 10 non-clicks. As real sample size $n \\to \\infty$, the data term dominates the prior, and the posterior mean "
        "converges asymptotically to the sample mean $\\bar{x}$.",
        title="The Epistemic Nature of Hyperparameters",
        kind="info"
    ))
    story.append(Spacer(1, 8))

    # 3.5 Sequential Bayesian Updating
    story.append(Paragraph("3.5 Sequential Bayesian Updating: Today's Posterior is Tomorrow's Prior", STYLES['SectionHeader']))
    story.append(Paragraph(
        "One of the most powerful properties of Bayesian inference is its inherently recursive, streaming nature. "
        "When an agent observes data sequentially over time $t = 1, 2, \\dots, T$, it never needs to store the entire historical dataset in memory. "
        "It updates its belief state iteratively.",
        STYLES['Body']
    ))

    story.append(create_math_box(
        "P(H \\mid E_1, E_2, \\dots, E_t) = \\frac{P(E_t \\mid H) \\cdot P(H \\mid E_1, \\dots, E_{t-1})}{P(E_t \\mid E_1, \\dots, E_{t-1})}",
        "3.7"
    ))
    story.append(Spacer(1, 4))

    story.append(create_callout(
        "<b>Theorem: Equivalence of Sequential and Batch Inference:</b><br/>"
        "If observations $E_1, E_2, \\dots, E_T$ are conditionally independent given hypothesis $H$, updating the prior $P(H)$ "
        "one observation at a time yields the <b>exact identical posterior distribution</b> as updating in a single batch with all $T$ observations together.<br/>"
        "<i>Proof Sketch:</i> By conditional independence, $P(E_{1:T} \\mid H) = \\prod_{i=1}^T P(E_i \\mid H)$. Applying Bayes' rule directly to the batch gives "
        "$P(H \\mid E_{1:T}) \\propto P(H) \\prod_{i=1}^T P(E_i \\mid H)$. Expanding the step-by-step recursion $P(H \\mid E_1) \\propto P(E_1 \\mid H)P(H)$, "
        "then $P(H \\mid E_1, E_2) \\propto P(E_2 \\mid H)P(H \\mid E_1) \\propto P(E_2 \\mid H)P(E_1 \\mid H)P(H)$ telescopically reproduces the exact same product. "
        "This mathematical invariance makes Bayesian updating optimal for real-time streaming pipelines, Kalman Filters, and online RL agents.",
        title="Mathematical Invariance of Sequential Updating",
        kind="proof"
    ))
    
    story.append(PageBreak())
    return story
