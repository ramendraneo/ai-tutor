"""
Chapter 6: The Modern Agentic AI Connection
Detailed textbook section (~5 pages of rigorous content).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter6():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 6", STYLES['SubsectionHeader']))
    story.append(Paragraph("The Modern Agentic AI Connection: POMDPs & Belief States", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # 6.1 POMDPs
    story.append(Paragraph("6.1 Partially Observable Markov Decision Processes (POMDPs)", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In naive AI tutorials, agents are modeled under standard Markov Decision Processes (MDPs), where the agent possesses "
        "perfect, omniscient knowledge of the environment state $s_t$. In production software engineering, autonomous coding agents "
        "and multi-agent swarms operate under <b>extreme partial observability</b>. A coding agent does not see the entire operating system, "
        "compiler internals, or remote database state; it receives noisy textual feedback from terminal outputs, compiler logs, and API responses.",
        STYLES['Body']
    ))

    story.append(create_callout(
        "A <b>Partially Observable Markov Decision Process (POMDP)</b> is formally defined as a 7-tuple: "
        "$(\\mathcal{S}, \\mathcal{A}, \\mathcal{T}, \\mathcal{R}, \\Omega_o, \\mathcal{O}, \\gamma)$:<br/>"
        "• $\\mathcal{S}$: True hidden state space of the environment (e.g. system files, network status).<br/>"
        "• $\\mathcal{A}$: Action space of the agent (e.g. tool invocations, shell commands, prompt generation).<br/>"
        "• $\\mathcal{T}(s' \\mid s, a)$: Transition probability function $P(S_{t+1} = s' \\mid S_t = s, A_t = a)$.<br/>"
        "• $\\mathcal{R}(s, a)$: Reward function rewarding task completion and penalizing latency/tokens.<br/>"
        "• $\\Omega_o$: Observation space (e.g. stdout, stderr, JSON tool response).<br/>"
        "• $\\mathcal{O}(o \\mid s', a)$: Observation emission model $P(O_{t+1} = o \\mid S_{t+1} = s', A_t = a)$.<br/>"
        "• $\\gamma \\in [0, 1)$: Discount factor.<br/><br/>"
        "<b>The Belief State $b(s)$</b> is a formal probability distribution over all hidden states: $b(s) = P(S_t = s \\mid h_t)$, "
        "where $h_t = (a_0, o_1, a_1, \\dots, o_t)$ is the entire execution history. The agent transforms a partially observable MDP over "
        "states into a fully observable continuous MDP over <b>belief space</b>.",
        title="Formal Mathematical Definition: POMDP",
        kind="theorem"
    ))
    story.append(Spacer(1, 8))

    # 6.2 Recursive Belief State Updating
    story.append(Paragraph("6.2 Recursive Belief State Updating: The Agent's Internal Mind", STYLES['SectionHeader']))
    story.append(Paragraph(
        "When an agent takes action $a$ and receives a new noisy observation $o$, how should it update its belief state from $b$ to $b'$? "
        "The update is governed by a two-stage Bayesian filter (identical in spirit to Kalman and Particle filtering):",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "b'(s') = \\frac{\\mathcal{O}(o \\mid s', a) \\sum_{s \\in \\mathcal{S}} \\mathcal{T}(s' \\mid s, a) b(s)}{P(o \\mid b, a)}",
        "6.1"
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "where the normalizing evidence denominator is the marginal probability of observing $o$:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "P(o \\mid b, a) = \\sum_{s' \\in \\mathcal{S}} \\mathcal{O}(o \\mid s', a) \\sum_{s \\in \\mathcal{S}} \\mathcal{T}(s' \\mid s, a) b(s)",
        "6.2"
    ))
    story.append(Spacer(1, 6))

    story.append(Paragraph("<b>Decomposition of the Update:</b>", STYLES['SubsectionHeader']))
    story.append(Paragraph(
        "1. <b>Prediction Step (Transition Dynamics):</b> $\\bar{b}(s') = \\sum_{s} \\mathcal{T}(s' \\mid s, a) b(s)$. "
        "The agent projects its existing belief forward in time using its world model of how actions affect reality.",
        STYLES['Bullet']
    ))
    story.append(Paragraph(
        "2. <b>Correction Step (Likelihood Conditioning):</b> $b'(s') \\propto \\mathcal{O}(o \\mid s', a) \\cdot \\bar{b}(s')$. "
        "The agent modulates its projected belief by the observation likelihood. If observation $o$ is virtually impossible under state $s'$, "
        "that state's probability collapses to zero.",
        STYLES['Bullet']
    ))
    story.append(Spacer(1, 8))

    # 6.3 Tool-Call Failure Recovery: Epistemic vs Aleatoric
    story.append(Paragraph("6.3 Tool-Call Failure Recovery: Epistemic vs. Aleatoric Uncertainty", STYLES['SectionHeader']))
    story.append(Paragraph(
        "A critical responsibility of a Lead AI Engineer is designing resilient tool-use loops in LLM agents. "
        "When a tool call fails (e.g. `execute_query()` returns an error), a naive agent enters an infinite loop repeating the exact "
        "same command. A production Bayesian agent diagnoses whether the failure stems from <b>aleatoric</b> or <b>epistemic</b> uncertainty.",
        STYLES['Body']
    ))

    uncertainty_headers = ["Uncertainty Dimension", "Physical Cause in Agent System", "Bayesian Diagnostic Pattern", "Architectural Recovery Strategy"]
    uncertainty_data = [
        ["Aleatoric Uncertainty\n(Irreducible / Stochastic)", "Transient network jitter, temporary 429 rate limit, database lock.", "P(Error | Code Correct, Network Noisy) > 0.8\nPrior belief in code correctness remains high.", "Exponential backoff with jitter.\nRetry without modifying arguments."],
        ["Epistemic Uncertainty\n(Reducible / Ignorance)", "Invalid schema, hallucinated SQL column, missing Python dependency.", "P(Error | Schema Bug) >> P(Error | Noise)\nError trace provides diagnostic evidence.", "Active reflection.\nInspect schema / Read file / Modify code."],
        ["Ontological Mismatch\n(Invalid World Model)", "Target API endpoint deprecated, permissions fundamentally denied.", "Consecutive failures across diverse arguments.\nP(Hypothesis Valid) -> 0.", "Escalate to human user or fall back to alternative tool provider."]
    ]
    story.append(create_styled_table(uncertainty_headers, uncertainty_data, col_widths=[110, 120, 134, 140]))
    story.append(Spacer(1, 8))

    story.append(create_callout(
        "<b>Sequential Bayesian Diagnosis in Action:</b> Suppose an agent calls an external API and gets `HTTP 500`.<br/>"
        "• Hypotheses: $H_{\\text{transient}}$ (Prior: 0.70) vs. $H_{\\text{bad\\_payload}}$ (Prior: 0.30).<br/>"
        "• The agent retries once: result is another `HTTP 500`. Under $H_{\\text{transient}}$, consecutive failures drop exponentially: "
        "$P(500, 500 \\mid H_{\\text{transient}}) = 0.1^2 = 0.01$. Under $H_{\\text{bad\\_payload}}$, the error is deterministic: $1.0^2 = 1.0$.<br/>"
        "• Updated Posterior: $P(H_{\\text{bad\\_payload}} \\mid 2\\text{ fails}) = \\frac{1.0 \\times 0.30}{(1.0 \\times 0.30) + (0.01 \\times 0.70)} = \\frac{0.30}{0.307} \\approx \\mathbf{97.7\\%}$!<br/>"
        "The agent immediately ceases retries and triggers parameter self-repair.",
        title="Agent Fault Diagnosis via Bayes Factor",
        kind="info"
    ))
    story.append(Spacer(1, 8))

    # 6.4 Active Information Gathering
    story.append(Paragraph("6.4 Active Information Gathering & Expected Information Gain", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In autonomous agent design, actions are bifurcated into two classes: <b>pragmatic actions</b> (actions that change the physical "
        "environment to harvest reward, such as editing code or transferring funds) and <b>epistemic actions</b> (actions that harvest information "
        "to reduce entropy, such as running `ls`, reading docstrings, or probing an endpoint).",
        STYLES['Body']
    ))

    story.append(Paragraph(
        "The agent selects epistemic actions that maximize the <b>Expected Information Gain</b> (Mutual Information) about hidden state $S$:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "I(S; O \\mid a) = H(b) - \\mathbb{E}_{o \\sim P(o \\mid b, a)} [ H(b') ]",
        "6.3"
    ))
    story.append(Spacer(1, 4))

    story.append(Paragraph(
        "where $H(b) = -\\sum_{s} b(s) \\log b(s)$ is the Shannon entropy of the current belief state. An epistemic action is highly valuable "
        "if the expected posterior belief $b'$ has drastically lower entropy (high certainty). An agent should inspect the environment before "
        "taking irreversible high-consequence actions.",
        STYLES['Body']
    ))
    story.append(Spacer(1, 8))

    # 6.5 Bayesian Optimization
    story.append(Paragraph("6.5 Bayesian Optimization for LLM Prompt & Hyperparameter Tuning", STYLES['SectionHeader']))
    story.append(Paragraph(
        "When optimizing expensive black-box objectives—such as evaluating an LLM prompt pipeline on a 10,000-sample benchmark or tuning "
        "learning rates for fine-tuning—evaluating $f(\\mathbf{x})$ costs real dollars and compute hours. Grid search and random search are painfully inefficient. "
        "<b>Bayesian Optimization (BayesOpt)</b> uses a probabilistic surrogate model to find the global optimum with minimal evaluations.",
        STYLES['Body']
    ))

    story.append(Paragraph(
        "1. <b>Surrogate Gaussian Process:</b> Models the objective function as a prior distribution over functions: "
        "$f(\\mathbf{x}) \\sim \\mathcal{GP}(m(\\mathbf{x}), k(\\mathbf{x}, \\mathbf{x}'))$. Given historical evaluations $\\mathcal{D}_{1:t}$, "
        "the GP yields a closed-form posterior mean $\\mu(\\mathbf{x})$ and epistemic uncertainty $\\sigma(\\mathbf{x})$ at every unvisited point.",
        STYLES['Body']
    ))
    story.append(Paragraph(
        "2. <b>Acquisition Functions:</b> Trade off exploration (high $\\sigma(\\mathbf{x})$) and exploitation (high $\\mu(\\mathbf{x})$). "
        "The standard <b>Upper Confidence Bound (UCB)</b> acquisition function is:",
        STYLES['Body']
    ))
    story.append(create_math_box(
        "\\alpha_{\\text{UCB}}(\\mathbf{x}) = \\mu(\\mathbf{x}) + \\kappa \\cdot \\sigma(\\mathbf{x})",
        "6.4"
    ))
    story.append(Spacer(1, 4))
    story.append(Paragraph(
        "The agent samples the next test candidate $\\mathbf{x}_{t+1} = \\arg\\max_{\\mathbf{x}} \\alpha_{\\text{UCB}}(\\mathbf{x})$, updates the GP posterior, "
        "and repeats, achieving state-of-the-art sample efficiency.",
        STYLES['Body']
    ))
    
    story.append(PageBreak())
    return story
