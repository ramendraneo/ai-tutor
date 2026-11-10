"""
Chapter 9: The Lead AI Engineer Practice Problem Set (30 In-Depth Problems & Solutions)
Textbook section (~7-8 pages of rigorous interview questions and step-by-step solutions).
"""

from reportlab.platypus import Paragraph, Spacer, PageBreak, KeepTogether, HRFlowable
from pdf_styles import STYLES, create_callout, create_math_box, create_styled_table, create_code_block

def build_chapter9():
    story = []
    
    # Chapter Title Banner
    story.append(Paragraph("CHAPTER 9", STYLES['SubsectionHeader']))
    story.append(Paragraph("The Lead AI Engineer Practice Problem Set (30 Problems & Solutions)", STYLES['ChapterHeader']))
    story.append(HRFlowable(width="100%", thickness=1.5, color=STYLES['ChapterHeader'].textColor, spaceAfter=12))
    story.append(Paragraph(
        "This chapter compiles 30 rigorous practice problems commonly encountered in Lead AI Engineer and Machine Learning Scientist "
        "interviews at top tier research labs and tech giants. Every problem is accompanied by a full, first-principles step-by-step solution.",
        STYLES['Body']
    ))
    story.append(Spacer(1, 6))

    # SECTION A: Q1 - Q6
    story.append(Paragraph("Section A: Probability Foundations & Combinatorics (Q1 - Q6)", STYLES['SectionHeader']))
    
    problems_a = [
        ("Problem 1: Pairwise vs. Mutual Independence",
         "A fair coin is tossed twice. Let event A = 'First toss is Heads', B = 'Second toss is Heads', and C = 'Both tosses have the same outcome'. Are events A, B, and C pairwise independent? Are they mutually independent?",
         "<b>Step 1: Compute individual probabilities:</b> Sample space Omega = {HH, HT, TH, TT}, each with prob 1/4. P(A) = 2/4 = 1/2, P(B) = 2/4 = 1/2, C = {HH, TT} so P(C) = 2/4 = 1/2.<br/>"
         "<b>Step 2: Check pairwise independence:</b><br/>"
         "• A cap B = {HH} -> P(A cap B) = 1/4 = P(A)*P(B) = (1/2)*(1/2) = 1/4. (Independent)<br/>"
         "• A cap C = {HH} -> P(A cap C) = 1/4 = P(A)*P(C) = 1/4. (Independent)<br/>"
         "• B cap C = {HH} -> P(B cap C) = 1/4 = P(B)*P(C) = 1/4. (Independent)<br/>"
         "Thus, A, B, and C are <b>strictly pairwise independent</b>.<br/>"
         "<b>Step 3: Check mutual independence:</b> A cap B cap C = {HH} -> P(A cap B cap C) = 1/4. But P(A)*P(B)*P(C) = (1/2)^3 = 1/8. Because 1/4 != 1/8, they are <b>NOT mutually independent</b>."),
        
        ("Problem 2: Linearity of Expectation in Graph Connections",
         "Consider an Erdös-Rényi random graph G(n, p) with n vertices where each of the (n choose 2) possible edges exists independently with probability p. What is the expected number of triangles in the graph?",
         "<b>Step 1: Indicator random variables:</b> The number of possible distinct triplets of vertices is (n choose 3). Let I_ijk be an indicator variable equal to 1 if vertices (i, j, k) form a triangle, and 0 otherwise.<br/>"
         "<b>Step 2: Triangle probability:</b> A triangle exists iff all 3 edges (i,j), (j,k), (i,k) exist. By independence: P(I_ijk = 1) = p * p * p = p^3. Thus E[I_ijk] = p^3.<br/>"
         "<b>Step 3: Total expected triangles:</b> Total triangles T = sum_{i < j < k} I_ijk. By <i>Linearity of Expectation</i> (which requires zero independence among triangles): E[T] = sum E[I_ijk] = (n choose 3) * p^3 = [n(n-1)(n-2) / 6] * p^3."),
        
        ("Problem 3: Memoryless Property of the Exponential Distribution",
         "Show that the continuous exponential distribution f(x) = lambda * exp(-lambda * x) for x >= 0 is memoryless: P(X > s + t | X > s) = P(X > t). What is the machine learning implication for model latency modeling?",
         "<b>Step 1: Survival function:</b> P(X > x) = int_x^infty lambda * e^{-lambda u} du = [-e^{-lambda u}]_x^infty = e^{-lambda x}.<br/>"
         "<b>Step 2: Conditional probability:</b> By definition: P(X > s + t | X > s) = P(X > s + t cap X > s) / P(X > s). Since s + t > s, the intersection is simply X > s + t. Thus:<br/>"
         "P(X > s + t | X > s) = P(X > s + t) / P(X > s) = e^{-lambda(s + t)} / e^{-lambda s} = e^{-lambda t} = P(X > t).<br/>"
         "<b>ML Implication:</b> If an API call or queue latency is modeled as exponential, the fact that an agent has already waited 5 seconds provides zero evidence about how much longer it will take. This is why multi-modal log-normal or Pareto distributions must be used for realistic timeout policies."),
        
        ("Problem 4: Law of Total Variance in Hierarchical Models",
         "A customer service LLM agent handles queries of two types: Simple (70% of traffic, response latency mean 200ms, std 30ms) and Complex (30% of traffic, response latency mean 1000ms, std 150ms). What is the total variance and standard deviation of response latency across all queries?",
         "Let Y be Query Type (S, C) and X be Latency. Use Eve's Law: Var(X) = E[Var(X|Y)] + Var(E[X|Y]).<br/>"
         "<b>Step 1: Expected conditional variance E[Var(X|Y)]:</b> Var(X|S) = 30^2 = 900. Var(X|C) = 150^2 = 22,500.<br/>"
         "E[Var(X|Y)] = 0.70 * 900 + 0.30 * 22,500 = 630 + 6,750 = 7,380 ms^2.<br/>"
         "<b>Step 2: Variance of conditional expectation Var(E[X|Y]):</b><br/>"
         "E[X] = E[E[X|Y]] = 0.70 * 200 + 0.30 * 1000 = 140 + 300 = 440 ms.<br/>"
         "E[(E[X|Y])^2] = 0.70 * (200^2) + 0.30 * (1000^2) = 0.70 * 40,000 + 0.30 * 1,000,000 = 28,000 + 300,000 = 328,000 ms^2.<br/>"
         "Var(E[X|Y]) = 328,000 - (440)^2 = 328,000 - 193,600 = 134,400 ms^2.<br/>"
         "<b>Step 3: Total variance:</b> Var(X) = 7,380 + 134,400 = 141,780 ms^2. Standard Deviation = sqrt(141,780) = <b>376.54 ms</b>. Notice how between-group variance dominates!"),
        
        ("Problem 5: Deriving Boole's Inequality (Union Bound) by Induction",
         "Prove by mathematical induction that for any finite sequence of events A_1, A_2, ..., A_n: P(bigcup_{i=1}^n A_i) <= sum_{i=1}^n P(A_i).",
         "<b>Base Case (n=2):</b> From inclusion-exclusion, P(A_1 cup A_2) = P(A_1) + P(A_2) - P(A_1 cap A_2). By Kolmogorov Axiom 1, P(A_1 cap A_2) >= 0. Therefore, P(A_1 cup A_2) <= P(A_1) + P(A_2). Base case holds.<br/>"
         "<b>Inductive Hypothesis:</b> Assume inequality holds for n = k: P(bigcup_{i=1}^k A_i) <= sum_{i=1}^k P(A_i).<br/>"
         "<b>Inductive Step (n = k + 1):</b> Define event B = bigcup_{i=1}^k A_i. Then bigcup_{i=1}^{k+1} A_i = B cup A_{k+1}.<br/>"
         "Applying the base case to the two events B and A_{k+1}: P(B cup A_{k+1}) <= P(B) + P(A_{k+1}).<br/>"
         "Substituting inductive hypothesis for P(B): P(B) + P(A_{k+1}) <= sum_{i=1}^k P(A_i) + P(A_{k+1}) = sum_{i=1}^{k+1} P(A_i). Q.E.D."),
        
        ("Problem 6: Poisson Approximation to the Binomial Distribution",
         "Let X ~ Binomial(n, p). Prove that as n -> infty and p -> 0 such that lambda = n*p remains constant, the PMF of X converges to a Poisson distribution with parameter lambda.",
         "Binomial PMF: P(X = k) = [n! / (k!(n-k)!)] * p^k * (1 - p)^{n - k}. Substitute p = lambda / n:<br/>"
         "= [n(n-1)...(n - k + 1) / k!] * (lambda / n)^k * (1 - lambda / n)^n * (1 - lambda / n)^{-k}.<br/>"
         "Rearrange terms:<br/>"
         "= (lambda^k / k!) * [n(n-1)...(n - k + 1) / n^k] * (1 - lambda / n)^n * (1 - lambda / n)^{-k}.<br/>"
         "Now take the limit as n -> infty:<br/>"
         "1. [n(n-1)...(n - k + 1) / n^k] -> 1.<br/>"
         "2. lim_{n -> infty} (1 - lambda / n)^n = e^{-lambda} (Euler's limit).<br/>"
         "3. lim_{n -> infty} (1 - lambda / n)^{-k} = 1^{-k} = 1.<br/>"
         "Multiplying the limits gives: lim_{n -> infty} P(X = k) = (lambda^k * e^{-lambda}) / k!. Q.E.D.")
    ]

    for title, q_text, sol_text in problems_a:
        story.append(Paragraph(f"<b>{title}</b>", STYLES['SubsectionHeader']))
        story.append(Paragraph(f"<i>Question:</i> {q_text}", STYLES['Body']))
        story.append(create_callout(sol_text, title="Detailed Solution & Proof", kind="info"))
        story.append(Spacer(1, 4))

    # SECTION B: Q7 - Q14
    story.append(Spacer(1, 6))
    story.append(Paragraph("Section B: Bayesian Updating & Diagnostic Paradoxes (Q7 - Q14)", STYLES['SectionHeader']))
    
    problems_b = [
        ("Problem 7: Sequential Updating in Fraud Detection",
         "A payment fraud detection model has a prior fraud rate of P(Fraud) = 0.002. A user makes a transaction from an unrecognized foreign IP (Likelihood Ratio P(IP | Fraud)/P(IP | Clean) = 15). 10 minutes later, the transaction amount exceeds $5,000 (Likelihood Ratio = 8). Assuming the two signals are conditionally independent given fraud status, compute the updated posterior probability after each event.",
         "<b>Use Odds Form:</b> Prior Odds = 0.002 / (1 - 0.002) = 0.002 / 0.998 approx 0.002004.<br/>"
         "<b>Event 1 (Foreign IP):</b> Bayes Factor BF_1 = 15. Posterior Odds 1 = BF_1 * Prior Odds = 15 * 0.002004 = 0.03006.<br/>"
         "P(Fraud | Event 1) = Odds / (1 + Odds) = 0.03006 / 1.03006 = <b>2.918%</b>.<br/>"
         "<b>Event 2 (High Amount):</b> BF_2 = 8. Posterior Odds 2 = BF_2 * Posterior Odds 1 = 8 * 0.03006 = 0.24048.<br/>"
         "P(Fraud | Event 1, Event 2) = 0.24048 / (1 + 0.24048) = <b>19.386%</b>. Notice how odds form simplifies multi-step updates into multiplication!"),
        
        ("Problem 8: The Three Prisoners Problem",
         "Three prisoners A, B, and C are on death row. The Governor randomly selects one to be pardoned, with equal probability 1/3. Prisoner A asks the warden: 'Tell me the name of one of my fellow prisoners who will be executed.' The warden agrees, but will never name A. If B is pardoned, warden names C. If C is pardoned, warden names B. If A is pardoned, warden flips a coin to name B or C. The warden names B. Prisoner A rejoices, thinking his probability of pardon is now 1/2. Is A correct?",
         "<b>No, Prisoner A's probability remains exactly 1/3!</b><br/>"
         "Let hypotheses be A, B, C (who is pardoned), each with prior 1/3. Let observation W_B be warden names B.<br/>"
         "• Likelihood P(W_B | A pardoned) = 1/2 (warden flips coin between B and C).<br/>"
         "• Likelihood P(W_B | B pardoned) = 0 (warden cannot name the pardoned prisoner).<br/>"
         "• Likelihood P(W_B | C pardoned) = 1.0 (warden cannot name A and cannot name C; forced to name B).<br/>"
         "P(W_B) = (1/2)(1/3) + 0(1/3) + 1(1/3) = 1/6 + 2/6 = 3/6 = 1/2.<br/>"
         "Posterior P(A | W_B) = [(1/2)*(1/3)] / (1/2) = (1/6)/(1/2) = <b>1/3</b>.<br/>"
         "Posterior P(C | W_B) = [1*(1/3)] / (1/2) = (1/3)/(1/2) = <b>2/3</b>. It is Prisoner C whose chances doubled, not A!"),
        
        ("Problem 9: Beta-Binomial Updating for Agent Tool Reliability",
         "An agent monitors an external SQL execution tool. The agent places a conjugate Beta(3, 7) prior on the tool's success probability theta. In the next 20 tool calls, 16 succeed and 4 fail. (a) What is the posterior distribution? (b) What is the posterior mean and mode? (c) Has the agent gained enough evidence to claim theta > 0.6 with high confidence?",
         "<b>(a) Posterior Distribution:</b> Under Beta-Binomial conjugacy, Beta(alpha', beta') = Beta(alpha + k, beta + n - k).<br/>"
         "alpha' = 3 + 16 = 19; beta' = 7 + 4 = 11. Posterior is <b>Beta(19, 11)</b>.<br/>"
         "<b>(b) Posterior Mean & Mode:</b><br/>"
         "Mean = alpha' / (alpha' + beta') = 19 / 30 = <b>0.6333 (63.33%)</b>.<br/>"
         "Mode = (alpha' - 1) / (alpha' + beta' - 2) = (19 - 1) / (30 - 2) = 18 / 28 = <b>0.6429 (64.29%)</b>.<br/>"
         "<b>(c) Confidence:</b> The prior mean was 3/10 = 0.30. The empirical batch mean was 16/20 = 0.80. The posterior mean (0.633) is a precision-weighted compromise. Evaluating the Beta CDF integral shows P(theta > 0.6) approx 65%, which is suggestive but insufficient for high-assurance SLA."),
        
        ("Problem 10: The Rare Defect Problem with Multi-Sensor Agreement",
         "A GPU chip manufacturing line produces 0.05% defective chips (P(D) = 0.0005). Three independent automated optical inspection (AOI) machines inspect each chip. Machine 1 has sensitivity 98%, false positive rate 2%. Machine 2 has sensitivity 95%, false positive rate 3%. Machine 3 has sensitivity 99%, false positive rate 1%. All three machines flag a chip as DEFECTIVE. What is the posterior probability that the chip is truly defective?",
         "Prior: P(D) = 0.0005, P(D^c) = 0.9995. Prior Odds = 0.0005 / 0.9995 approx 0.00050025.<br/>"
         "Bayes Factors for each machine:<br/>"
         "• BF_1 = P(M1 | D) / P(M1 | D^c) = 0.98 / 0.02 = 49.<br/>"
         "• BF_2 = 0.95 / 0.03 = 31.6667.<br/>"
         "• BF_3 = 0.99 / 0.01 = 99.<br/>"
         "By conditional independence of the 3 sensors: Total Bayes Factor = BF_1 * BF_2 * BF_3 = 49 * 31.6667 * 99 = 153,616.7.<br/>"
         "Posterior Odds = 153,616.7 * 0.00050025 = 76.847.<br/>"
         "Posterior P(D | M1, M2, M3) = 76.847 / (1 + 76.847) = <b>98.71%</b>! Multi-sensor consensus overcomes the extreme 1-in-2,000 base rate."),
        
        ("Problem 11: Simpson's Paradox in A/B Testing",
         "An AI search engine tests Model B against baseline Model A. Overall, Model A had a click-through rate (CTR) of 20% (200/1000) while Model B had a CTR of 18% (180/1000). However, on Mobile, Model B beat Model A (15% vs 10%), and on Desktop, Model B also beat Model A (30% vs 25%). Show how this is mathematically possible and explain how an AI Lead must allocate traffic.",
         "<b>Proof of Simpson's Paradox:</b><br/>"
         "• Mobile: Model A had 10/100 (10%). Model B had 120/800 (15%). -> Model B wins.<br/>"
         "• Desktop: Model A had 190/760 (25%). Model B had 60/200 (30%). -> Model B wins.<br/>"
         "• Aggregate: Model A total = (10 + 190) / (100 + 760) = 200 / 860 = 23.2%. Model B total = (120 + 60) / (800 + 200) = 180 / 1000 = 18.0%. Model A appears to win!<br/>"
         "<b>Root Confounder:</b> Device type is a confounding variable. Model B was allocated 80% to Mobile (which has a lower base CTR), whereas Model A was allocated 88% to Desktop (high base CTR). Traffic split was unstratified. The AI Lead must compute stratified propensity-weighted causal metrics."),
        
        ("Problem 12: Continuous Normal-Normal Bayesian Updating",
         "A sensor measures temperature with known measurement noise variance sigma^2 = 4.0. We place a Gaussian prior on the true temperature: theta ~ N(20.0, 9.0) (prior variance = 9.0). We observe 5 independent sensor readings with sample mean x_bar = 24.0. Compute the exact posterior distribution for theta.",
         "Conjugate Normal-Normal model with known variance.<br/>"
         "Prior mean mu_0 = 20.0, prior variance sigma_0^2 = 9.0 (prior precision tau_0 = 1/9).<br/>"
         "Sample mean x_bar = 24.0, sample size n = 5, measurement variance sigma^2 = 4.0 (data precision n / sigma^2 = 5/4 = 1.25).<br/>"
         "<b>Posterior Precision tau_N:</b> tau_N = 1/sigma_0^2 + n/sigma^2 = 1/9 + 5/4 = 4/36 + 45/36 = 49/36 approx 1.3611.<br/>"
         "Posterior Variance sigma_N^2 = 36/49 approx <b>0.7347</b>.<br/>"
         "<b>Posterior Mean mu_N:</b> mu_N = (mu_0 / sigma_0^2 + n * x_bar / sigma^2) / tau_N = (20 / 9 + 5 * 24 / 4) / (49 / 36) = (2.222 + 30.0) / 1.3611 = 32.222 / 1.3611 = <b>23.673</b>.<br/>"
         "Posterior distribution is <b>N(23.673, 0.735)</b>."),
        
        ("Problem 13: Deriving Jeffreys Prior for Bernoulli Distribution",
         "Jeffreys prior is an uninformative prior invariant under parameter reparameterization: p(theta) propto sqrt(I(theta)) where I(theta) is the Fisher Information. Derive the Jeffreys prior for the Bernoulli parameter theta in [0, 1].",
         "Bernoulli log-likelihood for single trial: log p(x | theta) = x * log(theta) + (1 - x) * log(1 - theta).<br/>"
         "First derivative: d/dtheta log p = x / theta - (1 - x) / (1 - theta).<br/>"
         "Second derivative: d^2/dtheta^2 log p = -x / theta^2 - (1 - x) / (1 - theta)^2.<br/>"
         "Fisher Information I(theta) = -E[d^2/dtheta^2 log p] = E[x]/theta^2 + E[1-x]/(1-theta)^2 = theta/theta^2 + (1-theta)/(1-theta)^2 = 1/theta + 1/(1-theta) = 1 / [theta(1 - theta)].<br/>"
         "Jeffreys prior: p(theta) propto sqrt(I(theta)) = 1 / sqrt(theta(1 - theta)) = theta^{-1/2} * (1 - theta)^{-1/2}.<br/>"
         "This is exactly the <b>Beta(1/2, 1/2)</b> distribution (the Arcsine distribution)."),
        
        ("Problem 14: The Monty Hall Fallacy with Unbalanced Host Preference",
         "In Monty Hall, suppose when Monty has a choice between Door 2 and Door 3 (because the car is behind Door 1), he chooses Door 3 with probability p in [0, 1] and Door 2 with probability 1 - p. Contestant chooses Door 1, and Monty opens Door 3. For what values of p should the contestant switch?",
         "P(C_1) = P(C_2) = P(C_3) = 1/3.<br/>"
         "Likelihood of Monty opening Door 3: P(O_3 | C_1) = p; P(O_3 | C_2) = 1 (forced); P(O_3 | C_3) = 0.<br/>"
         "Total probability P(O_3) = (1/3)*p + (1/3)*1 + 0 = (1 + p)/3.<br/>"
         "Posterior P(C_1 | O_3) = [(1/3)*p] / [(1+p)/3] = p / (1 + p).<br/>"
         "Posterior P(C_2 | O_3) = [(1/3)*1] / [(1+p)/3] = 1 / (1 + p).<br/>"
         "Contestant should switch whenever P(C_2 | O_3) >= P(C_1 | O_3) iff 1 / (1 + p) >= p / (1 + p) iff 1 >= p.<br/>"
         "Since p is a probability, p <= 1 always holds! Switching is <b>weakly dominant for all p</b> (with strict advantage for all p < 1).")
    ]

    for title, q_text, sol_text in problems_b:
        story.append(Paragraph(f"<b>{title}</b>", STYLES['SubsectionHeader']))
        story.append(Paragraph(f"<i>Question:</i> {q_text}", STYLES['Body']))
        story.append(create_callout(sol_text, title="Detailed Solution & Proof", kind="info"))
        story.append(Spacer(1, 4))

    # SECTION C: Q15 - Q22
    story.append(Spacer(1, 6))
    story.append(Paragraph("Section C: Machine Learning, MLE & MAP Derivations (Q15 - Q22)", STYLES['SectionHeader']))

    problems_c = [
        ("Problem 15: Closed-Form MLE for Univariate Gaussian",
         "Given N i.i.d. observations x_1, x_2, ..., x_N from N(mu, sigma^2), derive the maximum likelihood estimators for mu and sigma^2 from first principles.",
         "Log-likelihood: L(mu, sigma^2) = - (N/2)*log(2*pi) - (N/2)*log(sigma^2) - [1 / (2*sigma^2)] * sum_{i=1}^N (x_i - mu)^2.<br/>"
         "<b>Step 1: Estimate mu:</b> Take partial derivative wrt mu:<br/>"
         "dL/dmu = [1 / sigma^2] * sum_{i=1}^N (x_i - mu) = 0 => sum x_i - N*mu = 0 => <b>mu_hat = (1/N) * sum_{i=1}^N x_i</b> (sample mean).<br/>"
         "<b>Step 2: Estimate sigma^2:</b> Take partial derivative wrt s = sigma^2:<br/>"
         "dL/ds = -N / (2*s) + [1 / (2*s^2)] * sum_{i=1}^N (x_i - mu)^2 = 0.<br/>"
         "Multiply by 2*s^2: -N*s + sum_{i=1}^N (x_i - mu)^2 = 0 => <b>sigma_hat^2 = (1/N) * sum_{i=1}^N (x_i - mu_hat)^2</b>.<br/>"
         "Note: This MLE for variance is biased by a factor of (N-1)/N, which motivates Bessel's correction in sample variance."),
        
        ("Problem 16: Multinomial Naive Bayes Word Count Log-Odds Ratio",
         "In a binary text classification task (Spam vs. Ham), prove that the log-posterior ratio log[P(Spam | x) / P(Ham | x)] for a document vector of word counts x is a linear model w^T x + b.",
         "By Bayes' rule and Naive Bayes assumption:<br/>"
         "P(Spam | x) propto P(Spam) * prod_{v=1}^V (theta_{Spam, v})^{x_v}; P(Ham | x) propto P(Ham) * prod_{v=1}^V (theta_{Ham, v})^{x_v}.<br/>"
         "Take ratio and apply logarithm:<br/>"
         "log[P(Spam | x) / P(Ham | x)] = log[P(Spam)/P(Ham)] + sum_{v=1}^V log[(theta_{Spam, v} / theta_{Ham, v})^{x_v}]<br/>"
         "= log[P(Spam)/P(Ham)] + sum_{v=1}^V x_v * log(theta_{Spam, v} / theta_{Ham, v}).<br/>"
         "Define bias term b = log[P(Spam)/P(Ham)] and weight vector w_v = log(theta_{Spam, v} / theta_{Ham, v}).<br/>"
         "The equation is identically: <b>w^T x + b</b>. Naive Bayes is a linear classifier in feature count space!"),
        
        ("Problem 17: Empirical Bayes and Marginal Likelihood Maximization",
         "What is Empirical Bayes (Type-II Maximum Likelihood), and how does it differ from full Hierarchical Bayesian modeling?",
         "In standard Bayesian inference, hyperparameters alpha of the prior p(theta | alpha) are fixed a priori. In full hierarchical Bayes, alpha is assigned its own hyperprior p(alpha).<br/>"
         "In <b>Empirical Bayes</b>, hyperparameters alpha are estimated directly from the training data by maximizing the marginal likelihood (evidence):<br/>"
         "alpha_hat = argmax_alpha p(D | alpha) = argmax_alpha int p(D | theta) * p(theta | alpha) dtheta.<br/>"
         "<b>Tradeoff:</b> Empirical Bayes avoids the expensive computation of integrating over hyperpriors, but underestimates parameter uncertainty because it 'double-counts' the data to fit the prior."),
        
        ("Problem 18: Conjugate Dirichlet Posterior Mean Derivation",
         "Let p = (p_1, ..., p_K) ~ Dirichlet(alpha_1, ..., alpha_K) and counts c = (c_1, ..., c_K) ~ Multinomial(N, p). Prove that the posterior mean E[p_k | c] is a convex combination of the prior mean and the empirical sample frequency.",
         "Posterior is Dirichlet(alpha_1 + c_1, ..., alpha_K + c_K).<br/>"
         "Let alpha_0 = sum alpha_j, and total data count N = sum c_j. The posterior sum is alpha_0 + N.<br/>"
         "Posterior Mean: E[p_k | c] = (alpha_k + c_k) / (alpha_0 + N) = [alpha_0 / (alpha_0 + N)] * (alpha_k / alpha_0) + [N / (alpha_0 + N)] * (c_k / N).<br/>"
         "Notice that prior mean is mu_{0, k} = alpha_k / alpha_0, and sample proportion is f_k = c_k / N.<br/>"
         "Let weight w = alpha_0 / (alpha_0 + N) in [0, 1]. Then:<br/>"
         "<b>E[p_k | c] = w * mu_{0, k} + (1 - w) * f_k</b>. This rigorously demonstrates the shrinkage mechanism of Dirichlet priors!"),
        
        ("Problem 19: Bias-Variance Decomposition Derivation",
         "Prove the Bias-Variance Decomposition for mean squared error: E[(y - f_hat(x))^2] = Bias(f_hat(x))^2 + Var(f_hat(x)) + sigma^2.",
         "Assume true data model y = f(x) + epsilon where E[epsilon] = 0 and Var(epsilon) = sigma^2, independent of f_hat.<br/>"
         "Let y_bar = E[f_hat(x)]. Expand the error:<br/>"
         "y - f_hat(x) = (f(x) - y_bar) + (y_bar - f_hat(x)) + epsilon.<br/>"
         "Square and take expectations. Cross-terms vanish: E[epsilon * (...)] = 0 by independence; E[(f(x) - y_bar)(y_bar - f_hat(x))] = (f(x) - y_bar) * (y_bar - E[f_hat(x)]) = (f(x) - y_bar) * 0 = 0.<br/>"
         "Thus: E[(y - f_hat(x))^2] = (f(x) - E[f_hat(x)])^2 + E[(f_hat(x) - E[f_hat(x)])^2] + E[epsilon^2]<br/>"
         "= <b>[Bias(f_hat(x))]^2 + Var(f_hat(x)) + sigma^2 (Irreducible Noise)</b>."),
        
        ("Problem 20: Derivation of Softmax from Maximum Entropy",
         "Prove that the Boltzmann/Softmax distribution p_i = exp(z_i) / sum exp(z_j) is the distribution that maximizes Shannon entropy subject to expectation constraints on energy.",
         "Maximize Entropy H(p) = - sum p_i log p_i subject to sum p_i = 1 and sum p_i epsilon_i = E.<br/>"
         "Construct Lagrangian: L(p, lambda_0, beta) = - sum p_i log p_i - lambda_0 (sum p_i - 1) - beta (sum p_i epsilon_i - E).<br/>"
         "Take partial derivative wrt p_i: dL/dp_i = - log p_i - 1 - lambda_0 - beta * epsilon_i = 0.<br/>"
         "Solve for log p_i: log p_i = - (1 + lambda_0) - beta * epsilon_i => p_i = exp(- (1 + lambda_0)) * exp(- beta * epsilon_i).<br/>"
         "Normalizing by sum p_i = 1 forces the constant to be 1 / Z where Z = sum exp(- beta * epsilon_j). Setting z_i = - beta * epsilon_i gives the exact Softmax function. Q.E.D."),
        
        ("Problem 21: Logistic Regression Loss as Negative Log-Likelihood",
         "Show that minimizing the Binary Cross-Entropy (BCE) loss function is mathematically identical to maximizing the likelihood of a Bernoulli generalized linear model.",
         "Bernoulli likelihood for y_i in {0, 1}: P(y_i | x_i; w) = (p_i)^{y_i} * (1 - p_i)^{1 - y_i} where p_i = sigma(w^T x_i).<br/>"
         "Likelihood of dataset D: L(w) = prod_{i=1}^N (p_i)^{y_i} * (1 - p_i)^{1 - y_i}.<br/>"
         "Log-likelihood: log L(w) = sum_{i=1}^N [y_i log(p_i) + (1 - y_i) log(1 - p_i)].<br/>"
         "Multiplying by -1/N yields the exact Binary Cross-Entropy loss:<br/>"
         "J(w) = - (1/N) sum_{i=1}^N [y_i log p_i + (1 - y_i) log(1 - p_i)]. Minimizing J(w) maximizes log L(w)."),
        
        ("Problem 22: Fisher Information and the Cramér-Rao Lower Bound",
         "State the Cramér-Rao Lower Bound (CRLB) and explain why an unbiased estimator that achieves the bound is called 'efficient'.",
         "<b>Theorem (Cramér-Rao):</b> Let theta_hat be any unbiased estimator of scalar parameter theta (i.e. E[theta_hat] = theta). Then:<br/>"
         "Var(theta_hat) >= 1 / I_N(theta) = 1 / [N * I_1(theta)] where I_N(theta) is the Fisher Information of N samples.<br/>"
         "<b>Significance:</b> No unbiased estimator can have a variance smaller than the inverse Fisher Information. An estimator that achieves equality is called an <b>Efficient Estimator</b>. Under asymptotic normality, the Maximum Likelihood Estimator asymptotically achieves the CRLB.")
    ]

    for title, q_text, sol_text in problems_c:
        story.append(Paragraph(f"<b>{title}</b>", STYLES['SubsectionHeader']))
        story.append(Paragraph(f"<i>Question:</i> {q_text}", STYLES['Body']))
        story.append(create_callout(sol_text, title="Detailed Solution & Proof", kind="info"))
        story.append(Spacer(1, 4))

    # SECTION D: Q23 - Q30
    story.append(Spacer(1, 6))
    story.append(Paragraph("Section D: Agentic AI, POMDPs & System Architecture (Q23 - Q30)", STYLES['SectionHeader']))

    problems_d = [
        ("Problem 23: POMDP Belief State Representation for Code Search",
         "An autonomous coding agent searches for a bug across a codebase of 1,000 files. Let S in {1, ..., 1000} be the file containing the bug, with uniform prior b_0(s) = 1/1000. The agent runs a regex search tool over directory D_1 containing files 1 to 200. The search returns negative (no match). The regex tool has a false negative rate of 10% (P(No Match | Bug in D_1) = 0.10). What is the agent's updated belief that the bug is in directory D_1?",
         "Let event M^c = No Match.<br/>"
         "Prior P(Bug in D_1) = 200 / 1000 = 0.20; P(Bug outside D_1) = 800 / 1000 = 0.80.<br/>"
         "Likelihoods: P(M^c | Bug in D_1) = 0.10; P(M^c | Bug outside D_1) = 1.0 (cannot find bug where it doesn't exist).<br/>"
         "Evidence P(M^c) = (0.10)*(0.20) + (1.0)*(0.80) = 0.02 + 0.80 = 0.82.<br/>"
         "Posterior P(Bug in D_1 | M^c) = (0.02) / 0.82 = 2 / 82 = <b>2.439%</b>.<br/>"
         "The probability of the bug being in D_1 collapsed from 20% down to 2.44%."),
        
        ("Problem 24: Optimal Stopping and Information Gathering in Agents",
         "An agent can either give an immediate answer (Reward: +10 if correct, -20 if wrong) or execute an expensive web search tool (Cost: -1 reward, reveals ground truth with 90% accuracy). At what prior confidence threshold p = P(Agent is currently correct) is it mathematically optimal for the agent to answer immediately without calling the tool?",
         "Let p be prior confidence. Expected reward of immediate answer: R_direct(p) = 10*p + (-20)*(1 - p) = 30p - 20.<br/>"
         "If agent searches (cost -1), tool is accurate 90%. Expected correctness becomes 0.90 (or posterior upper bound): R_search = -1 + [10*(0.90) + (-20)*(0.10)] = -1 + [9 - 2] = +6.<br/>"
         "Direct answer is optimal when R_direct(p) >= R_search => 30p - 20 >= 6 => 30p >= 26 => <b>p >= 26/30 approx 86.67%</b>.<br/>"
         "If agent confidence is below 86.7%, calling the epistemic search tool maximizes expected utility!"),
        
        ("Problem 25: Thompson Sampling for Multi-Armed Bandit Tool Selection",
         "An autonomous coding agent has 3 competing LLM models for code generation: Claude 3.5 Sonnet, GPT-4o, and Gemini 1.5 Pro. Explain how Thompson Sampling uses Bayesian posteriors to solve the exploration-exploitation dilemma in choosing which model to route queries to.",
         "1. Maintain a conjugate Beta(alpha_i, beta_i) prior for each model i in {1, 2, 3}, initialized to Beta(1, 1).<br/>"
         "2. For each incoming user query, sample a random success rate theta_i ~ Beta(alpha_i, beta_i) for each model.<br/>"
         "3. Select the model with the highest sampled value: i^* = argmax_i theta_i.<br/>"
         "4. Route the query to model i^*. If generated code passes tests, increment alpha_{i^*}; if tests fail, increment beta_{i^*}.<br/>"
         "<b>Why it works:</b> Models with high uncertainty have wide Beta distributions and occasionally produce high samples, driving natural exploration. As sample count grows, the best model dominates automatically."),
        
        ("Problem 26: Upper Confidence Bound (UCB1) Regret Analysis",
         "State the UCB1 action selection formula for multi-armed bandits. Explain the role of the exploration bonus term sqrt(2 * ln(t) / N_i(t)).",
         "UCB1 Action: A_t = argmax_i [ mu_hat_i + sqrt(2 * ln(t) / N_i(t)) ].<br/>"
         "• mu_hat_i: Empirical mean reward of arm i so far (Exploitation).<br/>"
         "• sqrt(2 * ln(t) / N_i(t)): Exploration bonus derived from Hoeffding's inequality.<br/>"
         "As total time t increases, the bonus grows logarithmically for unvisited arms; but each time arm i is pulled, its denominator N_i(t) increases, shrinking its uncertainty. UCB1 achieves logarithmic regret O(log t), the theoretical lower bound proved by Lai & Robbins."),
        
        ("Problem 27: Bayesian Verification in Multi-Agent Consensus",
         "In a multi-agent debate architecture (e.g. 3 reviewer agents validating a code change), assume each reviewer has independent accuracy p = 0.80. What is the probability that a majority vote of 2-out-of-3 reviewers is correct? How does this generalize via Condorcet's Jury Theorem?",
         "Majority is correct if either 2 or 3 reviewers are correct.<br/>"
         "P(3 correct) = (0.80)^3 = 0.512.<br/>"
         "P(exactly 2 correct) = (3 choose 2) * (0.80)^2 * (0.20)^1 = 3 * 0.64 * 0.20 = 0.384.<br/>"
         "P(Majority Correct) = 0.512 + 0.384 = <b>0.896 (89.6%)</b>.<br/>"
         "<b>Condorcet's Jury Theorem:</b> If individual voter accuracy p > 0.5 and votes are conditionally independent, the probability of the majority being correct strictly increases with group size N and approaches 1.0 as N -> infty."),
        
        ("Problem 28: D-Separation in Causal Agent Execution Graphs",
         "Consider a causal DAG of agent variables: Goal (G) -> Plan (P) -> Tool Execution (T) -> Result (R). Also, Goal (G) -> Evaluation (E) and Result (R) -> Evaluation (E). Is Plan (P) independent of Result (R) given Tool Execution (T)? Is Goal (G) independent of Result (R) given Evaluation (E)?",
         "1. <b>P _|_ R | T:</b> Path is P -> T -> R. This is a serial causal chain. Conditioning on intermediary node T blocks the path. By d-separation, <b>Plan is conditionally independent of Result given T</b>.<br/>"
         "2. <b>G _|_ R | E:</b> Path is G -> E <- R. Node E is a <b>Collider (V-structure)</b>. Unconditionally, G and R are d-separated along this path. However, conditioning on collider E <i>unblocks</i> the path! Thus, <b>Goal and Result are DEPENDENT given E</b> (Explaining Away effect)."),
        
        ("Problem 29: Dynamic Time-Decayed Bayesian Priors for Concept Drift",
         "In a live production system, the ground truth tool reliability drifts over time. How can standard Beta-Binomial updating be modified to incorporate exponential forgetting of historical data?",
         "Instead of strict accumulation alpha_{t+1} = alpha_t + success, introduce an exponential decay discount factor gamma in (0, 1) (e.g. gamma = 0.95):<br/>"
         "alpha_{t+1} = gamma * alpha_t + success_t + (1 - gamma) * alpha_0.<br/>"
         "beta_{t+1} = gamma * beta_t + failure_t + (1 - gamma) * beta_0.<br/>"
         "This restricts the effective memory horizon to approximately N_eff = 1 / (1 - gamma) steps (e.g., gamma = 0.95 gives 20 steps memory), allowing the agent to track non-stationary performance."),
        
        ("Problem 30: System Architecture: Designing a Production Bayesian Agent Gatekeeper",
         "You are the Lead AI Architect at a fintech enterprise. You must design a Bayesian Gatekeeper service that intercepts LLM agent actions before database execution. Formulate the loss matrix, the posterior risk calculation, and the automated escalation threshold.",
         "<b>1. State Space:</b> S in {Safe, Dangerous}. Action Space: A in {Execute, Require_Human_Approval}.<br/>"
         "<b>2. Loss Matrix L(a, s):</b><br/>"
         "• L(Execute, Safe) = 0<br/>"
         "• L(Execute, Dangerous) = C_catastrophe ($1,000,000 regulatory fine & loss)<br/>"
         "• L(Human, Safe) = C_friction ($5 latency & human reviewer cost)<br/>"
         "• L(Human, Dangerous) = C_catch ($5 review cost, avoided danger)<br/>"
         "<b>3. Bayesian Risk Equation:</b> Given tool call features x and telemetry, compute posterior p = P(Dangerous | x).<br/>"
         "Expected Risk(Execute) = p * C_catastrophe.<br/>"
         "Expected Risk(Human) = C_friction.<br/>"
         "<b>4. Decision Rule:</b> Escalate to human whenever Expected Risk(Execute) > Expected Risk(Human):<br/>"
         "p * C_catastrophe > C_friction => <b>p > C_friction / C_catastrophe = 5 / 1,000,000 = 0.0005%</b>.<br/>"
         "Even a 1-in-200,000 probability of dangerous payload mandates human verification. This is optimal Bayes risk management in mission-critical AI.")
    ]

    for title, q_text, sol_text in problems_d:
        story.append(Paragraph(f"<b>{title}</b>", STYLES['SubsectionHeader']))
        story.append(Paragraph(f"<i>Question:</i> {q_text}", STYLES['Body']))
        story.append(create_callout(sol_text, title="Detailed Solution & Proof", kind="info"))
        story.append(Spacer(1, 4))
        
    return story
