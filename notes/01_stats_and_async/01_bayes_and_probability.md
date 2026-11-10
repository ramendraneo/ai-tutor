# 📘 Lesson 01: The Detective's Lie Detector & Bayes' Theorem

> **Theme**: Probability is not about counting coins in vacuum; it is the calculus of belief revision in the presence of noisy evidence.

---

## 🕵️ 1. The Intuitive Story: The Rare Disease Paradox

Imagine a city of **100,000 citizens**. A rare virus infects **0.1%** of the population ($1$ in $1,000$).

A diagnostic test has a **99% True Positive Rate (Sensitivity)** and a **1% False Positive Rate (1 - Specificity)**.

A patient tests **POSITIVE**. What is the probability they are actually sick?

### The Natural Frequencies Breakdown:
- **Sick group**: $100,000 \times 0.001 = 100\text{ people}$.
  - $99\% \times 100 = \mathbf{99\text{ test positive}}$.
  - $1\% \times 100 = 1\text{ false negative}$ (missed).
- **Healthy group**: $100,000 \times 0.999 = 99,900\text{ people}$.
  - $1\% \times 99,900 = \mathbf{999\text{ healthy people test positive!}}$ (false alarms).

$$\text{Total Positives} = 99 + 999 = 1,098$$

$$\mathbb{P}(\text{Sick} \mid \text{Positive}) = \frac{99}{1,098} \approx \mathbf{9.01\%}$$

> 💡 **The Core Lesson**: Even with a 99% accurate test, there is a **~91% chance the patient is completely healthy**! When the **Prior** is rare, false alarms easily swamp real positives.

---

## 📐 2. The Formal Mathematical Derivations

### Conditional Probability & Product Rule
$$\mathbb{P}(A \cap B) = \mathbb{P}(A \mid B)\mathbb{P}(B) = \mathbb{P}(B \mid A)\mathbb{P}(A)$$

### Bayes' Theorem
$$\mathbb{P}(A \mid B) = \frac{\mathbb{P}(B \mid A) \cdot \mathbb{P}(A)}{\mathbb{P}(B)}$$

### Expanded with Law of Total Probability
$$\mathbb{P}(A \mid B) = \frac{\mathbb{P}(B \mid A)\mathbb{P}(A)}{\mathbb{P}(B \mid A)\mathbb{P}(A) + \mathbb{P}(B \mid \neg A)\mathbb{P}(\neg A)}$$

Where:
- $\mathbb{P}(A)$ = **Prior**: Confidence in hypothesis $A$ before seeing evidence.
- $\mathbb{P}(B \mid A)$ = **Likelihood**: Probability evidence $B$ occurs given $A$ is true.
- $\mathbb{P}(B)$ = **Marginal Evidence**: Total probability of seeing evidence $B$ across all possible states of reality.
- $\mathbb{P}(A \mid B)$ = **Posterior**: Updated belief in $A$ after observing evidence $B$.

$$\mathbf{\text{Posterior}} \propto \mathbf{\text{Likelihood}} \times \mathbf{\text{Prior}}$$

---

## 🧪 3. What Happens on a Second Positive Test? (Sequential Bayesian Updating)

This illustrates the true superpower of Bayes: **Today's Posterior becomes Tomorrow's Prior!**

Suppose our patient takes a second, independent test from a different lab (also 99% sensitive, 1% false positive rate), and it **also comes back positive**.

- **New Prior**: $\mathbb{P}(\text{Sick}) = 0.0901$ (from test 1).
- **New Healthy Prior**: $\mathbb{P}(\text{Healthy}) = 1 - 0.0901 = 0.9099$.
- **Likelihood**: $\mathbb{P}(\text{Pos}_2 \mid \text{Sick}) = 0.99$.
- **False Alarm**: $\mathbb{P}(\text{Pos}_2 \mid \text{Healthy}) = 0.01$.

$$\mathbb{P}(\text{Sick} \mid \text{Pos}_2) = \frac{0.99 \times 0.0901}{(0.99 \times 0.0901) + (0.01 \times 0.9099)}$$

$$\mathbb{P}(\text{Sick} \mid \text{Pos}_2) = \frac{0.0892}{0.0892 + 0.0091} = \frac{0.0892}{0.0983} \approx \mathbf{90.7\%}$$

Two independent 99% tests flipped the probability from **0.1% $\to$ 9% $\to$ 91%**!

---

## 🐍 4. Python Simulation (Executable)

```python
import numpy as np

def simulate_bayesian_tests(n_citizens=1_000_000, prevalence=0.001, tpr=0.99, fpr=0.01):
    # 1. Generate ground truth population (1 = sick, 0 = healthy)
    is_sick = (np.random.rand(n_citizens) < prevalence).astype(int)
    
    # 2. Simulate Test 1
    # Sick people test positive with probability tpr
    # Healthy people test positive with probability fpr
    test1_pos = np.where(is_sick == 1, 
                         np.random.rand(n_citizens) < tpr, 
                         np.random.rand(n_citizens) < fpr)
    
    # Filter to those who tested positive on Test 1
    t1_pos_mask = test1_pos == True
    p_sick_given_t1 = np.mean(is_sick[t1_pos_mask])
    
    # 3. Simulate Test 2 for those who tested positive on Test 1
    n_t1 = np.sum(t1_pos_mask)
    test2_pos = np.where(is_sick[t1_pos_mask] == 1,
                         np.random.rand(n_t1) < tpr,
                         np.random.rand(n_t1) < fpr)
    
    t2_pos_mask = test2_pos == True
    p_sick_given_both = np.mean(is_sick[t1_pos_mask][t2_pos_mask])
    
    print(f"Base Prevalence: {prevalence * 100:.2f}%")
    print(f"P(Sick | 1st Positive Test): {p_sick_given_t1 * 100:.2f}% (Theory ~9.0%)")
    print(f"P(Sick | 2nd Positive Test): {p_sick_given_both * 100:.2f}% (Theory ~90.7%)")

if __name__ == "__main__":
    simulate_bayesian_tests()
```

---

## 🔗 5. Where This Powers Machine Learning & AI

| ML Subfield | How Bayes is the Secret Engine |
| :--- | :--- |
| **Naive Bayes Classifier** | Calculates $\mathbb{P}(y \mid \mathbf{x}) \propto \mathbb{P}(y) \prod_{j=1}^d \mathbb{P}(x_j \mid y)$ under feature independence. |
| **L2 Regularization (Ridge)** | Equivalent to Maximum A Posteriori (MAP) estimation assuming a zero-mean **Gaussian Prior** on weights $\mathcal{N}(0, \sigma^2)$. |
| **L1 Regularization (Lasso)** | Equivalent to MAP estimation assuming a zero-mean **Laplacian Prior** on weights $\text{Laplace}(0, b)$, which has a sharp peak at zero causing sparsity! |
| **Agentic AI Belief State** | When an LLM agent executes a tool and receives an error `{"error": 404}`, it computes an updated belief state before planning the next tool call. |
