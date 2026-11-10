"""
Assignment 1.1: Sequential Bayesian Inference Simulator
Curriculum: 6-Month AI Mastery (Month 1, Week 1)

Task:
Write a clean, vectorized Bayesian updating class `BayesianDetector` in Python.
Given:
- prior_prevalence: float (e.g. 0.001)
- sensitivity (TPR): float (e.g. 0.99)
- false_positive_rate (FPR): float (e.g. 0.01)

Implement:
1. update(test_result: bool) -> float:
   Updates the internal belief (posterior) and returns it.
2. reset():
   Resets belief back to initial prior_prevalence.
3. n_tests_to_confidence(target_confidence=0.999) -> int:
   Calculates how many consecutive positive tests are required
   to reach `target_confidence` (e.g. 99.9% certainty).
"""

class BayesianDetector:
    def __init__(self, prior_prevalence: float = 0.001, tpr: float = 0.99, fpr: float = 0.01):
        self.prior = prior_prevalence
        self.initial_prior = prior_prevalence
        self.tpr = tpr
        self.fpr = fpr
        self.history = [prior_prevalence]

    def update(self, test_is_positive: bool = True) -> float:
        """
        Calculates posterior probability P(Hypothesis | Evidence) using Bayes' Theorem.
        Today's posterior becomes tomorrow's prior!
        """
        p_hyp = self.prior
        p_not_hyp = 1.0 - p_hyp

        if test_is_positive:
            # P(Evidence | Hypothesis) = TPR
            # P(Evidence | Not Hypothesis) = FPR
            likelihood = self.tpr
            false_alarm = self.fpr
        else:
            # Negative test:
            # P(Negative | Hypothesis) = 1 - TPR (False Negative Rate)
            # P(Negative | Not Hypothesis) = 1 - FPR (True Negative Rate)
            likelihood = 1.0 - self.tpr
            false_alarm = 1.0 - self.fpr

        marginal_evidence = (likelihood * p_hyp) + (false_alarm * p_not_hyp)
        posterior = (likelihood * p_hyp) / marginal_evidence

        self.prior = posterior
        self.history.append(posterior)
        return posterior

    def reset(self):
        self.prior = self.initial_prior
        self.history = [self.initial_prior]

    def n_tests_to_confidence(self, target_confidence: float = 0.999) -> int:
        """
        How many consecutive positive tests does it take to reach target_confidence?
        """
        detector = BayesianDetector(self.initial_prior, self.tpr, self.fpr)
        count = 0
        while detector.prior < target_confidence and count < 100:
            count += 1
            detector.update(test_is_positive=True)
        return count


if __name__ == "__main__":
    detector = BayesianDetector(prior_prevalence=0.001, tpr=0.99, fpr=0.01)
    
    print("=== Sequential Bayesian Updating Simulation ===")
    print(f"Initial Prior P(Sick): {detector.prior * 100:.3f}%")
    
    post1 = detector.update(test_is_positive=True)
    print(f"After Test 1 (Positive): {post1 * 100:.2f}%")
    
    post2 = detector.update(test_is_positive=True)
    print(f"After Test 2 (Positive): {post2 * 100:.2f}%")
    
    post3 = detector.update(test_is_positive=True)
    print(f"After Test 3 (Positive): {post3 * 100:.2f}%")
    
    steps = detector.n_tests_to_confidence(0.999)
    print(f"\nConsecutive positive tests needed for >99.9% certainty: {steps} tests")
