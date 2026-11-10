"""
Chapter 2: Conditional Probability, Independence & The Chain Rule
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter2():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 2", STYLES['SubsectionHeader']))
    story.append(Paragraph("Conditional Probability, Independence & The Chain Rule", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # 2.1 The Geometry of Conditional Probability
    story.append(Paragraph("2.1 The Geometry of Conditioning: Slicing the Universe", STYLES['SectionHeader']))
    story.append(Paragraph(
        "All reasoning in artificial intelligence is conditional reasoning. An autonomous agent never perceives the entire state "
        "of the universe in an unconditioned vacuum; it observes an error code, a sensor stream, or a user prompt, and evaluates "
        "the state of the world <i>given</i> that evidence.",
        STYLES['Body']
    ))
    
    story.append(create_callout(
        "For any two events $A, B \\in \\mathcal{F}$ with $P(B) > 0$, the <b>conditional probability</b> of $A$ given $B$ is defined as:<br/>"
        "<font face='Courier-Bold'>P(A | B) = \\frac{P(A \\cap B)}{P(B)}</font><br/>"
        "If $P(B) = 0$, the classical ratio is undefined, requiring advanced measure-theoretic conditioning via the Radon-Nikodym derivative.",
        title="Formal Definition: Conditional Probability",
        kind="theorem"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Geometric Intuition:</b> Geometrically, conditioning on an event $B$ performs two operations on the probability space:<br/>"
        "1. <b>Dimension / Domain Truncation:</b> All outcomes outside of $B$ are discarded. The effective sample space collapses from $\\Omega$ to $B$. "
        "Any outcome in $A$ that does not intersect $B$ is assigned probability zero.<br/>"
        "2. <b>Renormalization:</b> Because Kolmogorov's second axiom requires the total probability of the active universe to equal 1, "
        "the remaining intersection area $A \\cap B$ must be scaled upward by the normalization factor $1 / P(B)$.",
        STYLES['Body']
    ))
    story.append(Spacer(1, 6))

    # 2.2 Independence vs Mutual Exclusivity
    story.append(Paragraph("2.2 Independence vs. Mutual Exclusivity: The Canonical Novice Trap", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In AI engineering interviews, conflating <i>independence</i> with <i>mutual exclusivity</i> is the single most common "
        "conceptual blunder. They are not merely different; in non-trivial probability spaces, they are diametrically opposite.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "• <b>Mutual Exclusivity (Disjointness):</b> A set-theoretic property. Two events $A$ and $B$ are mutually exclusive if they cannot "
        "occur simultaneously: $A \\cap B = \\emptyset$, which implies $P(A \\cap B) = 0$.<br/>"
        "• <b>Independence:</b> An information-theoretic property. Two events $A$ and $B$ are independent if the occurrence of $B$ provides "
        "<b>zero information</b> about the likelihood of $A$: $P(A | B) = P(A)$, which is equivalent to $P(A \\cap B) = P(A)P(B)$.<br/><br/>"
        "<b>The Critical Consequence:</b> If two non-trivial events ($P(A) > 0, P(B) > 0$) are mutually exclusive, they can <b>NEVER</b> be independent! "
        "If $A$ occurs, the probability of $B$ instantly drops to 0 ($P(B|A) = 0 \\ne P(B)$). Knowing $A$ occurred gives you <i>maximal</i> information about $B$.",
        title="Independence vs. Disjointness",
        kind="warning"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Pairwise vs. Mutual (Joint) Independence:</b>", STYLES['SubsectionHeader']))
    story.append(Paragraph(
        "A set of three events $\{A, B, C\}$ is <b>pairwise independent</b> if $P(A \\cap B) = P(A)P(B)$, $P(A \\cap C) = P(A)P(C)$, "
        "and $P(B \\cap C) = P(B)P(C)$. However, pairwise independence does <i>not</i> imply that the three events are <b>mutually independent</b>. "
        "Mutual independence strictly requires the additional condition that $P(A \\cap B \\cap C) = P(A)P(B)P(C)$.",
        STYLES['Body']
    ))
    
    story.append(create_callout(
        "<b>Bernstein's Canonical Counterexample (1927):</b> Consider an urn containing 4 equally likely balls with colored stripes:<br/>"
        "• Ball 1: Red and Green<br/>"
        "• Ball 2: Red and Blue<br/>"
        "• Ball 3: Green and Blue<br/>"
        "• Ball 4: Red, Green, and Blue<br/>"
        "Let $R, G, B$ be the events of drawing a ball with Red, Green, and Blue stripes respectively. Each event has $P(R) = P(G) = P(B) = 2/4 = 1/2$.<br/>"
        "The pairwise intersections: $P(R \\cap G) = P(\\text{Ball 1 or 4}) = 2/4 = 1/4 = P(R)P(G)$. Thus, $R, G, B$ are <b>pairwise independent</b>.<br/>"
        "However, $P(R \\cap G \\cap B) = P(\\text{Ball 4}) = 1/4 \\ne P(R)P(G)P(B) = 1/8$! Knowing that <i>both</i> Red and Green are present increases "
        "the probability of Blue to $1/2$ (since it must be Ball 4 out of {Ball 1, Ball 4}, so $P(B | R, G) = 1/2 \\ne 1/4$). Pairwise independence fails to guarantee joint independence.",
        title="Bernstein's Counterexample: Pairwise != Mutual Independence",
        kind="proof"
    ))
    story.append(Spacer(1, 8))

    # 2.3 Conditional Independence & Graphical Models
    story.append(Paragraph("2.3 Conditional Independence: The Cornerstone of Scalable AI", STYLES['SectionHeader']))
    story.append(Paragraph(
        "If every variable in an AI system depended directly on every other variable, the joint distribution of $d$ binary variables "
        "would require storing $2^d - 1$ distinct parameters. For $d=100$, $2^{100} \\approx 1.26 \\times 10^{30}$, far exceeding the number "
        "of atoms in the observable universe. Scalable Machine Learning and Probabilistic Graphical Models (PGMs) exist solely because "
        "real-world systems exhibit <b>conditional independence</b>.",
        STYLES['Body']
    ))

    story.append(create_math_box("A \\perp B \\mid C \\iff P(A, B \\mid C) = P(A \\mid C) P(B \\mid C)", "2.1"))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "Equivalently, conditional independence states that $P(A \\mid B, C) = P(A \\mid C)$. Once the conditioning variable $C$ is known, "
        "learning $B$ provides zero marginal information about $A$.",
        STYLES['Body']
    ))

    graph_headers = ["Graphical Canonical Pattern", "Structure & Factorization", "Behavior Before vs After Conditioning"]
    graph_data = [
        ["Common Cause (Fork / Diverging)", "A <- C -> B\nP(A,B,C) = P(C)P(A|C)P(B|C)", "A and B are DEPENDENT unconditionally. Once C is conditioned upon, A and B become INDEPENDENT (A _|_ B | C)."],
        ["Causal Chain (Linear / Serial)", "A -> C -> B\nP(A,B,C) = P(A)P(C|A)P(B|C)", "A and B are DEPENDENT. Once intermediary state C is observed, information flow is blocked: A _|_ B | C."],
        ["Common Effect (Collider / V-Structure)", "A -> C <- B\nP(A,B,C) = P(A)P(B)P(C|A,B)", "A and B are strictly INDEPENDENT unconditionally! But conditioning on C (or its descendants) makes A and B DEPENDENT (Berkson's Paradox)."]
    ]
    story.append(create_styled_table(graph_headers, graph_data, col_widths=[120, 184, 200]))
    story.append(Spacer(1, 8))

    story.append(create_callout(
        "<b>Collider Conditioning (Explaining Away):</b> Suppose you test a software agent. Event $A$ = Bug in Core Parser. "
        "Event $B$ = Network Outage. Both independently can cause Event $C$ = System Crash ($A \\to C \\leftarrow B$). "
        "Unconditionally, a code bug and a network outage are independent. However, once you observe that the system has crashed ($C=1$), "
        "if a network engineer confirms there is a major network outage ($B=1$), the probability that the parser is buggy ($A$) immediately drops. "
        "The network outage 'explains away' the crash. In PGMs and Bayesian networks, conditioning on a collider opens an active path of dependence.",
        title="Agent Architecture: The 'Explaining Away' Phenomenon",
        kind="info"
    ))
    story.append(Spacer(1, 8))

    # 2.4 Law of Total Probability & Total Variance
    story.append(Paragraph("2.4 The Law of Total Probability, Total Expectation, & Eve's Law", STYLES['SectionHeader']))
    story.append(Paragraph(
        "The Law of Total Probability provides the mathematical machinery for <b>marginalization</b>—integrating out nuisance variables "
        "to evaluate the unconditional probability of a target event.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "Let $\{B_1, B_2, \\dots, B_k\}$ be a formal <b>partition</b> of the sample space $\\Omega$, meaning: "
        "(i) $B_i \\cap B_j = \\emptyset$ for all $i \\ne j$, and (ii) $\\bigcup_{i=1}^k B_i = \\Omega$, with $P(B_i) > 0$. "
        "Then for any arbitrary event $A \\subseteq \\Omega$:<br/>"
        "<font face='Courier-Bold'>P(A) = \\sum_{i=1}^k P(A \\cap B_i) = \\sum_{i=1}^k P(A \\mid B_i) P(B_i)</font><br/>"
        "In continuous probability spaces, this generalizes to the marginal integral: $p(x) = \\int_{-\\infty}^\\infty p(x \\mid y) p(y) dy$.",
        title="Theorem: The Law of Total Probability",
        kind="theorem"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>The Hierarchical Laws of Statistics:</b>", STYLES['SubsectionHeader']))
    story.append(Paragraph(
        "In hierarchical Bayesian models and reinforcement learning value functions, we rely on two profound extensions of total probability:",
        STYLES['Body']
    ))
    
    story.append(Paragraph(
        "<b>1. The Law of Total Expectation (Adam's Law / Tower Property):</b><br/>"
        "<font face='Courier-Bold'>E[X] = E_Y [ E_{X|Y} [ X \\mid Y ] ]</font><br/>"
        "The unconditional expectation of $X$ is the expectation over $Y$ of the conditional expectation of $X$ given $Y$. "
        "In RL, the Bellman equation $V^\\pi(s) = E_{a \\sim \\pi, s' \\sim P}[r + \\gamma V^\\pi(s')]$ is a direct invocation of the Tower Property.",
        STYLES['Bullet']
    ))
    story.append(Spacer(1, 3))

    story.append(Paragraph(
        "<b>2. The Law of Total Variance (Eve's Law):</b><br/>"
        "<font face='Courier-Bold'>\\text{Var}(X) = E_Y [ \\text{Var}(X \\mid Y) ] + \\text{Var}_Y ( E[X \\mid Y] )</font><br/>"
        "Total variance decomposes cleanly into: <i>(Expected Unexplained Variance)</i> + <i>(Variance Explained by Conditioning on Y)</i>. "
        "This formula provides the theoretical foundation for ANOVA, $R^2$ in linear regression, and active learning uncertainty estimation.",
        STYLES['Bullet']
    ))
    story.append(Spacer(1, 8))

    # 2.5 The Probability Chain Rule & LLM Autoregression
    story.append(Paragraph("2.5 The Probability Chain Rule: How Transformers Model Language", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Repeated application of conditional probability yields the <b>Probability Chain Rule</b> (also called the General Product Rule). "
        "For any collection of $n$ events $A_1, A_2, \\dots, A_n$:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "P(A_1, A_2, \\dots, A_n) = P(A_1) \\cdot P(A_2 \\mid A_1) \\cdot P(A_3 \\mid A_1, A_2) \\dots P(A_n \\mid A_1, \\dots, A_{n-1}) = \\prod_{i=1}^n P(A_i \\mid A_{&lt;i})",
        "2.2"
    ))
    story.append(Spacer(1, 6))

    story.append(create_callout(
        "Every modern decoder-only Large Language Model (such as GPT-4, Llama 3, or Gemini 1.5) is an empirical neural approximation of "
        "Equation 2.2. A text sequence is a sequence of discrete tokens $\\mathbf{w} = (w_1, w_2, \\dots, w_T)$. The joint probability of an "
        "entire response is factored identically by the chain rule:<br/>"
        "<font face='Courier-Bold'>P(w_1, w_2, \\dots, w_T) = \\prod_{t=1}^T P(w_t \\mid w_1, w_2, \\dots, w_{t-1}; \\Theta)</font><br/>"
        "The self-attention mechanism and causal masking enforce this exact conditional factorization. The model computes a categorical distribution "
        "over the vocabulary for token $w_t$ conditioned strictly on all historical tokens $w_{&lt;t}$. Autoregressive generation is nothing other "
        "than sampling sequentially from this exact chain-rule decomposition.",
        title="Deep Learning Connection: Autoregressive Transformers as Pure Chain Rule",
        kind="info"
    ))
    
    story.append(PageBreak())
    return story
