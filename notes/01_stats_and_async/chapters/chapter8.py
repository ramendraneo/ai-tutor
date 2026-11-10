"""
Chapter 8: Production Python Implementation Labs
Detailed textbook section (~5 pages of rigorous code & architectural explanations).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter8():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 8", STYLES['SubsectionHeader']))
    story.append(Paragraph("Production Python Implementation Labs", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    
    # Lab 1
    story.append(Paragraph("8.1 Lab 1: Vectorized Sequential Bayesian Diagnostic Engine", STYLES['SectionHeader']))
    story.append(Paragraph(
        "In production ML pipelines, Bayesian updating must be vectorized, robust to floating-point underflow, and capable of "
        "tracking multiple competing hypotheses simultaneously across streaming telemetry. Below is the production implementation "
        "of a streaming Bayesian updater with logarithmic odds representation.",
        STYLES['Body']
    ))

    lab1_code = '''import numpy as np
from dataclasses import dataclass
from typing import Dict, List, Tuple

@dataclass
class Hypothesis:
    name: str
    prior: float
    likelihood_fn: dict  # mapping from observation key to P(obs | hypothesis)

class BayesianDiagnosticEngine:
    """
    Vectorized streaming Bayesian inference engine with log-space stability
    and support for arbitrary discrete observation spaces.
    """
    def __init__(self, hypotheses: List[str], priors: np.ndarray):
        self.hypotheses = hypotheses
        assert np.isclose(np.sum(priors), 1.0), "Priors must sum to 1.0"
        self.log_beliefs = np.log(priors.astype(np.float64))
        self.history: List[np.ndarray] = [np.exp(self.log_beliefs)]
        
    @property
    def current_beliefs(self) -> np.ndarray:
        # Numerically stable softmax normalization from log-beliefs
        max_log = np.max(self.log_beliefs)
        exp_vals = np.exp(self.log_beliefs - max_log)
        return exp_vals / np.sum(exp_vals)
        
    def update(self, likelihoods: np.ndarray) -> np.ndarray:
        """
        Updates beliefs using vectorized log-likelihood addition.
        likelihoods: array of P(evidence | H_i) for each hypothesis.
        """
        eps = 1e-15  # prevent log(0)
        log_likelihoods = np.log(np.clip(likelihoods, eps, 1.0))
        self.log_beliefs += log_likelihoods
        
        # Normalize in log space
        max_log = np.max(self.log_beliefs)
        self.log_beliefs -= (max_log + np.log(np.sum(np.exp(self.log_beliefs - max_log))))
        
        posterior = self.current_beliefs
        self.history.append(posterior)
        return posterior

# Demonstration: Real-Time Diagnostic Test Updating
engine = BayesianDiagnosticEngine(
    hypotheses=["Healthy (H0)", "Diseased (H1)"],
    priors=np.array([0.999, 0.001])
)
# Test specifications: Sensitivity=0.99, Specificity=0.95 -> P(+ | H0)=0.05, P(+ | H1)=0.99
pos_likelihoods = np.array([0.05, 0.99])
p1 = engine.update(pos_likelihoods)
print(f"Posterior after Test 1 Positive: Diseased = {p1[1]*100:.3f}%")  # ~1.943%
p2 = engine.update(pos_likelihoods)
print(f"Posterior after Test 2 Positive: Diseased = {p2[1]*100:.3f}%")  # ~28.18%
p3 = engine.update(pos_likelihoods)
print(f"Posterior after Test 3 Positive: Diseased = {p3[1]*100:.3f}%")  # ~88.62%'''
    
    story.append(create_code_block(lab1_code))
    story.append(Spacer(1, 8))

    # Lab 2
    story.append(Paragraph("8.2 Lab 2: Naive Bayes from Scratch (Gaussian & Multinomial with Laplace Smoothing)", STYLES['SectionHeader']))
    story.append(Paragraph(
        "To truly master Naive Bayes for technical interviews, an engineer should be capable of implementing both "
        "Gaussian Naive Bayes (for continuous sensor features) and Multinomial Naive Bayes (for token counts) with Laplace smoothing "
        "from first principles using only pure NumPy.",
        STYLES['Body']
    ))

    lab2_code = '''class GaussianNaiveBayesScratch:
    """
    Production-grade Gaussian Naive Bayes classifier built from first principles.
    Implements closed-form MLE for Gaussian parameters with variance regularization.
    """
    def __init__(self, var_smoothing: float = 1e-9):
        self.var_smoothing = var_smoothing
        self.classes = None
        self.class_priors = None
        self.means = None
        self.variances = None
        
    def fit(self, X: np.ndarray, y: np.ndarray):
        N, d = X.shape
        self.classes = np.unique(y)
        K = len(self.classes)
        
        self.class_priors = np.zeros(K)
        self.means = np.zeros((K, d))
        self.variances = np.zeros((K, d))
        
        for k, c in enumerate(self.classes):
            X_c = X[y == c]
            self.class_priors[k] = len(X_c) / N
            self.means[k, :] = np.mean(X_c, axis=0)
            # Add variance smoothing epsilon to prevent division by zero
            self.variances[k, :] = np.var(X_c, axis=0) + self.var_smoothing
            
        return self
        
    def predict_log_proba(self, X: np.ndarray) -> np.ndarray:
        N, d = X.shape
        K = len(self.classes)
        log_posteriors = np.zeros((N, K))
        
        for k in range(K):
            prior_term = np.log(self.class_priors[k])
            # Gaussian log-density: -0.5*log(2*pi*sigma^2) - ((x - mu)^2 / (2*sigma^2))
            var = self.variances[k, :]
            mean = self.means[k, :]
            log_likelihood = -0.5 * np.sum(np.log(2.0 * np.pi * var)) \\
                             - 0.5 * np.sum(((X - mean) ** 2) / var, axis=1)
            log_posteriors[:, k] = prior_term + log_likelihood
            
        return log_posteriors
        
    def predict(self, X: np.ndarray) -> np.ndarray:
        log_post = self.predict_log_proba(X)
        return self.classes[np.argmax(log_post, axis=1)]'''
    
    story.append(create_code_block(lab2_code))
    story.append(Spacer(1, 8))

    # Lab 3
    story.append(Paragraph("8.3 Lab 3: Production Autonomous Agent Belief State Tracker", STYLES['SectionHeader']))
    story.append(Paragraph(
        "Below is an architectural implementation of a production Agent Tool Belief Tracker. When an autonomous agent encounters "
        "intermittent failures across tool executions, this module maintains a Bayesian belief state over latent system conditions "
        "(e.g., transient network glitch vs. authentication expiration vs. schema corruption) and computes dynamic action recommendations.",
        STYLES['Body']
    ))

    lab3_code = '''from enum import Enum

class FailureHypothesis(str, Enum):
    TRANSIENT_NETWORK = "transient_network"
    SCHEMA_MISMATCH = "schema_mismatch"
    AUTH_EXPIRED = "auth_expired"
    SYSTEM_CRASH = "system_crash"

class AgentToolBeliefTracker:
    def __init__(self):
        self.hypotheses = list(FailureHypothesis)
        self.beliefs = {
            FailureHypothesis.TRANSIENT_NETWORK: 0.50,
            FailureHypothesis.SCHEMA_MISMATCH: 0.30,
            FailureHypothesis.AUTH_EXPIRED: 0.15,
            FailureHypothesis.SYSTEM_CRASH: 0.05,
        }
        self.emission_matrix = {
            "HTTP_503_OR_429": {FailureHypothesis.TRANSIENT_NETWORK: 0.85, FailureHypothesis.SCHEMA_MISMATCH: 0.01, FailureHypothesis.AUTH_EXPIRED: 0.02, FailureHypothesis.SYSTEM_CRASH: 0.12},
            "HTTP_400_INVALID_ARG": {FailureHypothesis.TRANSIENT_NETWORK: 0.01, FailureHypothesis.SCHEMA_MISMATCH: 0.90, FailureHypothesis.AUTH_EXPIRED: 0.01, FailureHypothesis.SYSTEM_CRASH: 0.08},
            "HTTP_401_UNAUTHORIZED": {FailureHypothesis.TRANSIENT_NETWORK: 0.01, FailureHypothesis.SCHEMA_MISMATCH: 0.02, FailureHypothesis.AUTH_EXPIRED: 0.95, FailureHypothesis.SYSTEM_CRASH: 0.02},
        }

    def observe_failure(self, error_signature: str, consecutive_count: int):
        likelihoods = self.emission_matrix.get(error_signature, {h: 0.25 for h in self.hypotheses})
        adj = {}
        for h, lk in likelihoods.items():
            adj[h] = lk * (0.25 ** (consecutive_count - 1)) if h == FailureHypothesis.TRANSIENT_NETWORK and consecutive_count > 1 else lk
        unnorm = {h: adj[h] * self.beliefs[h] for h in self.hypotheses}
        total = sum(unnorm.values()) + 1e-15
        self.beliefs = {h: v / total for h, v in unnorm.items()}

    def recommend_action(self):
        hyp = max(self.beliefs, key=self.beliefs.get)
        actions = {
            FailureHypothesis.TRANSIENT_NETWORK: "EXPONENTIAL_BACKOFF_RETRY",
            FailureHypothesis.SCHEMA_MISMATCH: "REFLECT_AND_REPAIR_TOOL_ARGS",
            FailureHypothesis.AUTH_EXPIRED: "REFRESH_CREDENTIALS_AND_REAUTH",
            FailureHypothesis.SYSTEM_CRASH: "ESCALATE_TO_HUMAN_OPERATOR",
        }
        return actions[hyp], self.beliefs[hyp]'''

    story.append(create_code_block(lab3_code))
    story.append(Spacer(1, 8))

    story.append(create_callout(
        "<b>Architectural Takeaway for AI Leads:</b> In high-scale agent deployments (such as enterprise customer service or "
        "code-generation agents), deterministic 'if-else' error handling produces brittle cascades. "
        "A Bayesian belief state tracker allows agents to quantify their own confidence and make rational decisions under uncertainty.",
        title="Why Enterprise Agents Require Belief State Tracking",
        kind="info"
    ))
    
    story.append(PageBreak())
    return story
