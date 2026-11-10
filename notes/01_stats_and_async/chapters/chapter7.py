"""
Chapter 7: Rigorous Mathematical Proofs & Theoretical Deep-Dive
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter7():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 7", STYLES['SubsectionHeader']))
    story.append(Paragraph("Rigorous Mathematical Proofs & Theoretical Deep-Dive", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # Proof 1
    story.append(Paragraph("7.1 Proof 1: Bayes' Theorem for Continuous Random Variables via Radon-Nikodym", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In elementary probability, Bayes' theorem is stated for discrete events using simple division: $P(A|B) = P(A \\cap B)/P(B)$. "
        "However, for continuous variables $X, Y \\in \\mathbb{R}^d$, the probability of hitting any exact point is zero ($P(Y=y) = 0$). "
        "A rigorous proof requires the <b>Radon-Nikodym Theorem</b>.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "<b>Theorem (Radon-Nikodym):</b> Let $\\mu$ and $\\nu$ be $\\sigma$-finite measures on a measurable space $(\\Omega, \\mathcal{F})$. "
        "If $\\nu$ is absolutely continuous with respect to $\\mu$ (denoted $\\nu \\ll \\mu$, meaning $\\mu(A) = 0 \\implies \\nu(A) = 0$), "
        "then there exists a unique measurable function $f: \\Omega \\to [0, \\infty)$ such that for every $A \\in \\mathcal{F}$:<br/>"
        "$\\nu(A) = \\int_A f \\, d\\mu$. The function $f$ is the Radon-Nikodym derivative, denoted $\\frac{d\\nu}{d\\mu}$.<br/><br/>"
        "<b>Derivation of Continuous Bayes' Rule:</b><br/>"
        "Let the joint distribution of $(X, Y)$ have joint density $f_{X,Y}(x, y)$ with respect to Lebesgue measure $\\lambda^2$. "
        "The marginal density of $Y$ is $f_Y(y) = \\int_{\\mathbb{R}} f_{X,Y}(x, y) dx$. "
        "By definition of conditional expectation, for any Borel set $B \\in \\mathcal{B}(\\mathbb{R})$:<br/>"
        "$P(X \\in B, Y \\in C) = \\int_C \\left( \\int_B f_{X \\mid Y}(x \\mid y) dx \\right) f_Y(y) dy = \\int_C \\int_B f_{X,Y}(x, y) dx dy$.<br/>"
        "Equating the Radon-Nikodym derivatives gives the continuous posterior density:<br/>"
        "<font face='Courier-Bold'>f_{X \\mid Y}(x \\mid y) = \\frac{f_{X,Y}(x, y)}{f_Y(y)} = \\frac{f_{Y \\mid X}(y \\mid x) f_X(x)}{\\int_{\\mathbb{R}} f_{Y \\mid X}(y \\mid x') f_X(x') dx'}</font>",
        title="Rigorous Continuous Formulation",
        kind="proof"
    ))
    story.append(Spacer(1, 8))

    # Proof 2
    story.append(Paragraph("7.2 Proof 2: Posterior Consistency & The Bernstein-von Mises Theorem", STYLES['SectionHeader']))
    story.append(Paragraph(
        "A fundamental question in machine learning is: <i>Does Bayesian inference converge to the true ground-truth parameter $\\theta^*$ "
        "as the number of training samples approaches infinity?</i>",
        STYLES['Body']
    ))

    story.append(create_callout(
        "<b>Doob's Posterior Consistency Theorem (1949):</b><br/>"
        "Let $X_1, X_2, \\dots, X_N$ be i.i.d. observations generated from a true distribution $P_{\\theta^*}$. "
        "Let $\\Pi(\\theta)$ be a prior distribution over parameter space $\\Theta$. If the true parameter $\\theta^*$ lies within the support "
        "of the prior (i.e. for every neighborhood $U$ of $\\theta^*$, $\\Pi(U) > 0$) and the model is identifiable, then the posterior "
        "distribution converges weakly to a Dirac measure concentrated at $\\theta^*$ with probability 1 as $N \\to \\infty$:<br/>"
        "<font face='Courier-Bold'>\\Pi(\\cdot \\mid X_1, \\dots, X_N) \\xrightarrow{w} \\delta_{\\theta^*} \\quad \\text{almost surely as } N \\to \\infty</font><br/><br/>"
        "<b>The Bernstein-von Mises Theorem (The Bayesian Central Limit Theorem):</b><br/>"
        "Furthermore, as $N \\to \\infty$, the posterior distribution $P(\\theta \\mid \\mathcal{D}_N)$ becomes asymptotically normal, "
        "completely independent of the initial choice of prior distribution:<br/>"
        "<font face='Courier-Bold'>P(\\theta \\mid \\mathcal{D}_N) \\approx \\mathcal{N}\\left( \\hat{\\theta}_{\\text{MLE}}, \\frac{1}{N} \\mathcal{I}(\\theta^*)^{-1} \\right)</font><br/>"
        "where $\\mathcal{I}(\\theta^*) = -\\mathbb{E}_{X}\\left[ \\nabla^2 \\log p(X \\mid \\theta^*) \\right]$ is the Fisher Information Matrix. "
        "In the large-data limit, the frequentist MLE and the Bayesian posterior mean become mathematically indistinguishable.",
        title="Asymptotic Convergence of Bayesian Inference",
        kind="proof"
    ))
    story.append(Spacer(1, 8))

    # Proof 3
    story.append(Paragraph("7.3 Proof 3: Matrix Calculus Derivation of Closed-Form Ridge Regression", STYLES['SectionHeader']))
    story.append(Paragraph(
        "We now derive the complete analytical closed-form solution for Gaussian MAP (Ridge Regression) using matrix calculus.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "Let the design matrix be $\\mathbf{X} \\in \\mathbb{R}^{N \\times d}$ and target vector be $\\mathbf{y} \\in \\mathbb{R}^N$. "
        "The negative log-posterior objective function $\\mathcal{L}(\\mathbf{w})$ is:<br/>"
        "$\\mathcal{L}(\\mathbf{w}) = \\frac{1}{2\\sigma^2} \\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\frac{1}{2\\tau^2} \\|\\mathbf{w}\\|_2^2$.<br/>"
        "Expand the quadratic matrix terms:<br/>"
        "$\\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 = (\\mathbf{y} - \\mathbf{X}\\mathbf{w})^T (\\mathbf{y} - \\mathbf{X}\\mathbf{w}) = \\mathbf{y}^T \\mathbf{y} - 2 \\mathbf{w}^T \\mathbf{X}^T \\mathbf{y} + \\mathbf{w}^T \\mathbf{X}^T \\mathbf{X} \\mathbf{w}$.<br/>"
        "$\\|\\mathbf{w}\\|_2^2 = \\mathbf{w}^T \\mathbf{w}$.<br/>"
        "Substitute $\\lambda = \\frac{\\sigma^2}{\\tau^2}$ and multiply the entire objective by $\\sigma^2$:<br/>"
        "$J(\\mathbf{w}) = \\frac{1}{2} \\left( \\mathbf{y}^T \\mathbf{y} - 2 \\mathbf{w}^T \\mathbf{X}^T \\mathbf{y} + \\mathbf{w}^T \\mathbf{X}^T \\mathbf{X} \\mathbf{w} + \\lambda \\mathbf{w}^T \\mathbf{w} \\right)$.<br/>"
        "Compute the vector derivative with respect to $\\mathbf{w}$ using standard matrix calculus rules ($\\nabla_\\mathbf{w} (\\mathbf{w}^T \\mathbf{A} \\mathbf{w}) = 2\\mathbf{A}\\mathbf{w}$ for symmetric $\\mathbf{A}$, and $\\nabla_\\mathbf{w} (\\mathbf{w}^T \\mathbf{b}) = \\mathbf{b}$):<br/>"
        "$\\nabla_\\mathbf{w} J(\\mathbf{w}) = -\\mathbf{X}^T \\mathbf{y} + \\mathbf{X}^T \\mathbf{X} \\mathbf{w} + \\lambda \\mathbf{w} = (\\mathbf{X}^T \\mathbf{X} + \\lambda \\mathbf{I}) \\mathbf{w} - \\mathbf{X}^T \\mathbf{y}$.<br/>"
        "Setting the gradient to the zero vector $\\mathbf{0}$:<br/>"
        "$(\\mathbf{X}^T \\mathbf{X} + \\lambda \\mathbf{I}) \\mathbf{w}^* = \\mathbf{X}^T \\mathbf{y}$.<br/>"
        "Because $\\mathbf{X}^T \\mathbf{X}$ is positive semi-definite and $\\lambda \\mathbf{I}$ with $\\lambda > 0$ is strictly positive definite, "
        "the matrix $(\\mathbf{X}^T \\mathbf{X} + \\lambda \\mathbf{I})$ is guaranteed to be <b>strictly non-singular and invertible</b> (even if $d > N$!). "
        "Inverting gives the unique global optimum:<br/>"
        "<font face='Courier-Bold'>\\mathbf{w}_{\\text{Ridge}}^* = (\\mathbf{X}^T \\mathbf{X} + \\lambda \\mathbf{I})^{-1} \\mathbf{X}^T \\mathbf{y}</font>",
        title="Full Matrix Calculus Derivation: Ridge Estimator",
        kind="proof"
    ))
    story.append(Spacer(1, 8))

    # Proof 4
    story.append(Paragraph("7.4 Proof 4: Subgradient Analysis of Lasso & The Soft-Thresholding Operator", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Unlike Ridge regression, the Lasso objective $\\|\\mathbf{y} - \\mathbf{X}\\mathbf{w}\\|_2^2 + \\lambda \\|\\mathbf{w}\\|_1$ "
        "is non-differentiable at $w_j = 0$. To analyze the solution, we employ <b>subgradient calculus</b>.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "<b>The Subdifferential of the Absolute Value:</b><br/>"
        "The subgradient $\\partial |w|$ is defined as: $\\{+1\\}$ if $w > 0$, $\\{-1\\}$ if $w < 0$, and the entire interval $[-1, +1]$ if $w = 0$.<br/>"
        "Consider an orthogonal design matrix where $\\mathbf{X}^T \\mathbf{X} = \\mathbf{I}$. The objective decouples into $d$ independent 1D problems:<br/>"
        "$J(w_j) = \\frac{1}{2} (w_j - \\hat{w}_j^{\\text{OLS}})^2 + \\lambda |w_j|$.<br/>"
        "Taking the subgradient and setting to zero: $0 \\in (w_j - \\hat{w}_j^{\\text{OLS}}) + \\lambda \\partial |w_j|$, which means $\\hat{w}_j^{\\text{OLS}} - w_j \\in \\lambda \\partial |w_j|$.<br/>"
        "• Case 1: If $w_j > 0$, then $\\hat{w}_j^{\\text{OLS}} - w_j = \\lambda \\implies w_j = \\hat{w}_j^{\\text{OLS}} - \\lambda$ (valid only when $\\hat{w}_j^{\\text{OLS}} > \\lambda$).<br/>"
        "• Case 2: If $w_j < 0$, then $\\hat{w}_j^{\\text{OLS}} - w_j = -\\lambda \\implies w_j = \\hat{w}_j^{\\text{OLS}} + \\lambda$ (valid only when $\\hat{w}_j^{\\text{OLS}} < -\\lambda$).<br/>"
        "• Case 3: If $|\\hat{w}_j^{\\text{OLS}}| \\le \\lambda$, then $w_j = 0$ satisfies the condition $0 \\in [- \\lambda, + \\lambda]$.<br/>"
        "Combining all three cases yields the famous <b>Soft-Thresholding Operator</b> $\\mathcal{S}_\\lambda$:<br/>"
        "<font face='Courier-Bold'>w_j^* = \\text{sign}(\\hat{w}_j^{\\text{OLS}}) \\cdot \\max\\left( |\\hat{w}_j^{\\text{OLS}}| - \\lambda, \\, 0 \\right)</font><br/>"
        "This proves mathematically why L1 regularization forces small coefficients exactly to zero, while L2 (Ridge) only shrinks them smoothly.",
        title="Proof: The Soft-Thresholding Operator in L1 Regularization",
        kind="proof"
    ))
    story.append(Spacer(1, 8))

    # Proof 5
    story.append(Paragraph("7.5 Proof 5: Information Theory: Minimizing KL Divergence is Equating to MLE", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Why is Maximum Likelihood the universal loss function of modern deep learning? "
        "The answer lies in Information Theory: <b>MLE is mathematically identical to minimizing the relative entropy (KL Divergence) "
        "between the empirical data distribution and the model</b>.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "Let $p_{\\text{data}}(x)$ be the true data-generating distribution, and let $p_\\theta(x)$ be our parameterized model family. "
        "The Kullback-Leibler (KL) Divergence from $p_\\theta$ to $p_{\\text{data}}$ is:<br/>"
        "$D_{\\text{KL}}(p_{\\text{data}} \\parallel p_\\theta) = \\mathbb{E}_{x \\sim p_{\\text{data}}}\\left[ \\log \\frac{p_{\\text{data}}(x)}{p_\\theta(x)} \\right] = \\mathbb{E}_{x \\sim p_{\\text{data}}}[\\log p_{\\text{data}}(x)] - \\mathbb{E}_{x \\sim p_{\\text{data}}}[\\log p_\\theta(x)]$.<br/>"
        "Notice that the first term, $- \\mathbb{E}[\\log p_{\\text{data}}(x)] = H(p_{\\text{data}})$, is the Shannon entropy of the true data generating process. "
        "Because it depends strictly on the environment and contains zero parameters $\\theta$, its gradient with respect to $\\theta$ is $\\mathbf{0}$.<br/>"
        "Therefore, minimizing KL Divergence over parameters $\\theta$ is:<br/>"
        "$\\arg\\min_\\theta D_{\\text{KL}}(p_{\\text{data}} \\parallel p_\\theta) = \\arg\\min_\\theta \\left( - \\mathbb{E}_{x \\sim p_{\\text{data}}}[\\log p_\\theta(x)] \\right) = \\arg\\max_\\theta \\mathbb{E}_{x \\sim p_{\\text{data}}}[\\log p_\\theta(x)]$.<br/>"
        "Replacing the true expectation with the empirical sample average over training set $\\mathcal{D} = \\{x_1, \\dots, x_N\\}$ yields:<br/>"
        "<font face='Courier-Bold'>\\arg\\max_\\theta \\frac{1}{N} \\sum_{i=1}^N \\log p_\\theta(x_i) \\equiv \\arg\\max_\\theta \\mathcal{L}(\\theta; \\mathcal{D})</font><br/>"
        "<b>Conclusion:</b> When you train a Transformer using Cross-Entropy Loss, you are directly minimizing the KL divergence from your LLM to the human text distribution.",
        title="Fundamental Theorem: MLE as KL Divergence Minimization",
        kind="proof"
    ))
    
    story.append(PageBreak())
    return story
