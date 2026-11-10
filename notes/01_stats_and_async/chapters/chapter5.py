"""
Chapter 5: The Classical Machine Learning Connection
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter5():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 5", STYLES['SubsectionHeader']))
    story.append(Paragraph("The Classical Machine Learning Connection: Naive Bayes & MAP", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # 5.1 Naive Bayes Classifier
    story.append(Paragraph("5.1 The Naive Bayes Classifier: Theory, Architecture & Decision Boundaries", STYLES['SectionHeader']))
    story.append(Paragraph(
        "The Naive Bayes classifier is the foundational baseline of probabilistic classification. Given an input feature vector "
        "$\\mathbf{x} = (x_1, x_2, \\dots, x_d)^T \\in \\mathbb{R}^d$ and a discrete class label $y \\in \\{1, 2, \\dots, K\\}$, "
        "the <b>Bayes Optimal Classifier</b> minimizes classification error by choosing the class that maximizes the posterior probability:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "\\hat{y} = \\arg\\max_{y} P(y \\mid \\mathbf{x}) = \\arg\\max_{y} \\frac{P(\\mathbf{x} \\mid y) P(y)}{P(\\mathbf{x})} = \\arg\\max_{y} P(\\mathbf{x} \\mid y) P(y)",
        "5.1"
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "<b>The 'Naive' Conditional Independence Assumption:</b> Estimating the full joint class-conditional distribution "
        "$P(x_1, \\dots, x_d \\mid y)$ directly requires exponential data in $d$. Naive Bayes makes the radical simplifying assumption "
        "that all $d$ features are <b>mutually conditionally independent</b> given the class label $y$:",
        STYLES['Body']
    ))
    story.append(create_math_box("P(\\mathbf{x} \\mid y) = \\prod_{j=1}^d P(x_j \\mid y)", "5.2"))
    story.append(Spacer(1, 4))

    story.append(create_callout(
        "<b>Log-Space Computation (Preventing Numerical Underflow):</b><br/>"
        "In high-dimensional feature spaces (e.g. text classification with $d = 50,000$ vocabulary terms), multiplying thousands of probabilities "
        "between 0 and 1 causes immediate floating-point underflow to 0.0 in IEEE 754 arithmetic. We always compute in the log domain:<br/>"
        "<font face='Courier-Bold'>\\hat{y} = \\arg\\max_{y} \\left[ \\log P(y) + \\sum_{j=1}^d \\log P(x_j \\mid y) \\right]</font><br/>"
        "This transforms expensive exponential products into numerically stable linear dot products.",
        title="Production Engineering: Log-Domain Stability",
        kind="info"
    ))
    story.append(Spacer(1, 8))

    # 5.2 Variants of Naive Bayes
    story.append(Paragraph("5.2 Variants of Naive Bayes & Generative Distributions", STYLES['SectionHeader']))
    story.append(Paragraph(
        "The difference between Naive Bayes models lies entirely in the parametric family chosen for the feature likelihood $P(x_j \\mid y)$:",
        STYLES['Body']
    ))

    nb_headers = ["Model Variant", "Feature Domain", "Likelihood Parameterization P(x_j | y)", "Maximum Likelihood Estimate (MLE)"]
    nb_data = [
        ["Gaussian Naive Bayes (GNB)", "Continuous real numbers x in R", "Gaussian density:\n(1 / sqrt(2*pi*sigma^2)) * exp(-(x - mu)^2 / (2*sigma^2))", "mu_yj = sample mean of feature j in class y\nsigma_yj^2 = sample variance of feature j in class y"],
        ["Multinomial Naive Bayes (MNB)", "Discrete word counts x in {0, 1, 2, ...}", "Multinomial distribution:\nProduct over terms (theta_yj)^(x_j)", "theta_yj = (Count of term j in class y + alpha) / (Total words in class y + alpha*V)"],
        ["Bernoulli Naive Bayes (BNB)", "Binary indicators x in {0, 1}", "Bernoulli distribution:\n(p_yj)^(x_j) * (1 - p_yj)^(1 - x_j)", "p_yj = (Docs in class y containing word j + alpha) / (Total docs in class y + 2*alpha)"],
        ["Categorical Naive Bayes", "Multi-class discrete categories", "Categorical PMF over K discrete levels", "Relative frequency of category k in class y with Dirichlet prior"]
    ]
    story.append(create_styled_table(nb_headers, nb_data, col_widths=[110, 94, 150, 150]))
    story.append(Spacer(1, 8))

    # 5.3 Zero-Probability Defect & Laplace Smoothing
    story.append(Paragraph("5.3 The Zero-Probability Defect & Additive Laplace Smoothing", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Consider a Multinomial Naive Bayes spam filter. Suppose the word <i>'antigravity'</i> never appeared in the spam training corpus. "
        "Its empirical maximum likelihood probability is $P(\\text{'antigravity'} \\mid \\text{Spam}) = 0$. "
        "If a new incoming email contains 'antigravity', the entire product in Equation 5.2 instantly collapses to zero: "
        "$P(\\mathbf{x} \\mid \\text{Spam}) = 0$, completely obliterating all other evidence (even if the email contains 100 other obvious spam keywords).",
        STYLES['Body']
    ))

    story.append(create_callout(
        "<b>Laplace (Add-1) Smoothing:</b> To eliminate the zero-probability defect, we add a pseudo-count of 1 to every vocabulary token:<br/>"
        "<font face='Courier-Bold'>\\hat{\\theta}_{y, j} = \\frac{N_{y, j} + 1}{\\sum_{k=1}^V N_{y, k} + V}</font><br/>"
        "where $N_{y, j}$ is the frequency of word $j$ in class $y$, and $V$ is the total vocabulary size.<br/>"
        "<b>The Bayesian Dirichlet Derivation:</b> Laplace smoothing is not an arbitrary ad-hoc trick. It is the exact posterior mean "
        "estimate of a Multinomial distribution under a symmetric <b>Dirichlet Prior</b> $\\text{Dirichlet}(\\alpha, \\dots, \\alpha)$ with $\\alpha = 1$. "
        "When $\\alpha < 1$ (e.g. $\\alpha = 0.1$), it is termed Lidstone smoothing.",
        title="Theorem: Laplace Smoothing as Dirichlet MAP",
        kind="theorem"
    ))
    story.append(Spacer(1, 8))

    # 5.4 MLE vs MAP
    story.append(Paragraph("5.4 Maximum Likelihood Estimation (MLE) vs. Maximum A Posteriori (MAP)", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In machine learning parameter estimation, we seek the optimal weight vector $\\mathbf{w}$ given a dataset $\\mathcal{D} = \\{(\\mathbf{x}_i, y_i)\\}_{i=1}^N$:",
        STYLES['Body']
    ))
    story.append(Paragraph(
        "• <b>Maximum Likelihood Estimation (MLE):</b> Maximizes solely the probability of the observed data under parameter $\\mathbf{w}$:<br/>"
        "<font face='Courier-Bold'>\\mathbf{w}_{\\text{MLE}} = \\arg\\max_{\\mathbf{w}} p(\\mathcal{D} \\mid \\mathbf{w}) = \\arg\\max_{\\mathbf{w}} \\sum_{i=1}^N \\log p(y_i \\mid \\mathbf{x}_i; \\mathbf{w})</font>",
        STYLES['Bullet']
    ))
    story.append(Paragraph(
        "• <b>Maximum A Posteriori (MAP):</b> Maximizes the full posterior probability of parameter $\\mathbf{w}$ incorporating prior belief $p(\\mathbf{w})$:<br/>"
        "<font face='Courier-Bold'>\\mathbf{w}_{\\text{MAP}} = \\arg\\max_{\\mathbf{w}} p(\\mathbf{w} \\mid \\mathcal{D}) = \\arg\\max_{\\mathbf{w}} \\left[ \\sum_{i=1}^N \\log p(y_i \\mid \\mathbf{x}_i; \\mathbf{w}) + \\log p(\\mathbf{w}) \\right]</font>",
        STYLES['Bullet']
    ))
    story.append(Spacer(1, 6))

    # 5.5 MAP as Regularization: Rigorous Derivations of Ridge and Lasso
    story.append(Paragraph("5.5 MAP as Regularization: The Rigorous Derivations of L2 (Ridge) and L1 (Lasso)", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Every seasoned AI practitioner knows that L2 regularization (weight decay) penalizes large squared weights and L1 regularization "
        "(Lasso) induces sparsity. But why? In Bayesian statistics, <b>regularization is simply the log-prior distribution over model weights</b>.",
        STYLES['Body']
    ))

    story.append(Paragraph(
        "Consider standard linear regression with Gaussian observation noise: $y_i = \\mathbf{w}^T \\mathbf{x}_i + \\epsilon_i$, "
        "where $\\epsilon_i \\sim \\mathcal{N}(0, \\sigma^2)$. The log-likelihood is:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "\\log p(\\mathbf{y} \\mid \\mathbf{X}, \\mathbf{w}) = -\\frac{N}{2}\\log(2\\pi\\sigma^2) - \\frac{1}{2\\sigma^2} \\sum_{i=1}^N (y_i - \\mathbf{w}^T \\mathbf{x}_i)^2 = -\\frac{1}{2\\sigma^2} \\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\text{const}",
        "5.3"
    ))
    story.append(Spacer(1, 4))

    story.append(create_callout(
        "<b>Rigorous Derivation of L2 Regularization (Ridge Regression):</b><br/>"
        "Assume a zero-mean isotropic Gaussian prior on weights: $\\mathbf{w} \\sim \\mathcal{N}(\\mathbf{0}, \\tau^2 \\mathbf{I})$. The prior density is:<br/>"
        "$p(\\mathbf{w}) = \\prod_{j=1}^d \\frac{1}{\\sqrt{2\\pi\\tau^2}} \\exp\\left(-\\frac{w_j^2}{2\\tau^2}\\right) = (2\\pi\\tau^2)^{-d/2} \\exp\\left(-\\frac{\\|\\mathbf{w}\\|_2^2}{2\\tau^2}\\right)$.<br/>"
        "Taking the log-prior: $\\log p(\\mathbf{w}) = -\\frac{1}{2\\tau^2} \\|\\mathbf{w}\\|_2^2 + \\text{const}$.<br/>"
        "The MAP optimization objective is:<br/>"
        "$\\mathbf{w}_{\\text{MAP}} = \\arg\\max_{\\mathbf{w}} [\\log p(\\mathbf{y} \\mid \\mathbf{X}, \\mathbf{w}) + \\log p(\\mathbf{w})] = \\arg\\min_{\\mathbf{w}} \\left[ \\frac{1}{2\\sigma^2} \\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\frac{1}{2\\tau^2} \\|\\mathbf{w}\\|_2^2 \\right]$.<br/>"
        "Multiplying through by $2\\sigma^2$ yields the exact canonical Ridge Regression objective:<br/>"
        "<font face='Courier-Bold'>\\arg\\min_{\\mathbf{w}} \\left[ \\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\lambda \\|\\mathbf{w}\\|_2^2 \\right] \\quad \\text{where } \\lambda = \\frac{\\sigma^2}{\\tau^2}</font><br/>"
        "<b>Conclusion:</b> L2 regularization is mathematically equivalent to placing a Gaussian prior on the weights. "
        "The regularization strength $\\lambda$ is the exact ratio of observation noise variance to prior weight variance!",
        title="Mathematical Proof: Ridge Regression is Gaussian MAP",
        kind="proof"
    ))
    story.append(Spacer(1, 6))

    story.append(create_callout(
        "<b>Rigorous Derivation of L1 Regularization (Lasso Regression):</b><br/>"
        "Assume an independent Laplace (double-exponential) prior on weights: $p(w_j) = \\frac{1}{2b} \\exp\\left(-\\frac{|w_j|}{b}\\right)$.<br/>"
        "The joint prior density is: $p(\\mathbf{w}) = (2b)^{-d} \\exp\\left(-\\frac{1}{b} \\sum_{j=1}^d |w_j|\\right) = (2b)^{-d} \\exp\\left(-\\frac{1}{b} \\|\\mathbf{w}\\|_1\\right)$.<br/>"
        "Taking the log-prior: $\\log p(\\mathbf{w}) = -\\frac{1}{b} \\|\\mathbf{w}\\|_1 + \\text{const}$.<br/>"
        "The MAP objective becomes:<br/>"
        "$\\mathbf{w}_{\\text{MAP}} = \\arg\\min_{\\mathbf{w}} \\left[ \\frac{1}{2\\sigma^2} \\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\frac{1}{b} \\|\\mathbf{w}\\|_1 \\right] = \\arg\\min_{\\mathbf{w}} \\left[ \\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\lambda \\|\\mathbf{w}\\|_1 \\right] \\quad \\text{where } \\lambda = \\frac{2\\sigma^2}{b}$.<br/>"
        "<b>Why Lasso Induces Exact Sparsity (Zero Weights):</b> The Laplace density has a sharp, non-differentiable cusp at $w_j = 0$ ($|w|$ has a subgradient $[-1, +1]$ at 0). "
        "The contours of the L1 ball are diamond-shaped with sharp corners on the coordinate axes. The quadratic loss ellipsoids contact the diamond "
        "predominantly at vertices where weights are exactly zero, performing automatic feature selection.",
        title="Mathematical Proof: Lasso Regression is Laplace MAP",
        kind="proof"
    ))
    
    story.append(PageBreak())
    return story
