# 📑 Machine Learning Quick Revision Cheatsheet

## 1. Classical Algorithms Summary Table

| Algorithm | Type | Assumptions | Time Complexity (Train) | Time Complexity (Predict) | Robust to Outliers? | Primary Hyperparameters |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Linear / Ridge Regression** | Parametric | Linearity, homoscedasticity, normality of residuals, no collinearity | $O(d^3 + n d^2)$ (Normal Eq) or $O(k \cdot n d)$ (GD) | $O(d)$ | ❌ Sensitive (L2 squared error) | $\lambda$ / $\alpha$ (regularization strength) |
| **Logistic Regression** | Parametric | Log-odds linear in $X$, independence of observations | $O(k \cdot n d)$ | $O(d)$ | ⚠️ Moderate | $C$ (inverse regularization), penalty (L1/L2) |
| **Decision Tree (CART)** | Non-parametric | None | $O(d \cdot n \log n)$ | $O(\text{depth}) \le O(\log n)$ | ✅ Highly robust | `max_depth`, `min_samples_split`, `criterion` |
| **Random Forest** | Ensemble (Bagging) | None | $O(M \cdot k \cdot n \log n)$ ($k = \sqrt{d}$) | $O(M \cdot \text{depth})$ | ✅ Very robust | `n_estimators`, `max_features`, `max_depth` |
| **GBDT / XGBoost** | Ensemble (Boosting) | None | $O(M \cdot d \cdot n \log n)$ | $O(M \cdot \text{depth})$ | ✅ Robust | `learning_rate`, `n_estimators`, `max_depth`, `subsample` |
| **SVM (RBF Kernel)** | Non-parametric | Data separable in mapped feature space | $O(n^2 d)$ to $O(n^3)$ | $O(N_{sv} \cdot d)$ | ⚠️ Moderate (slack variables $\xi$) | $C$, $\gamma$ (kernel coefficient) |
| **K-Nearest Neighbors** | Non-parametric | Points close in metric space share labels | $O(0)$ (Lazy learner) | $O(n d)$ (Brute) or $O(d \log n)$ (KD-Tree) | ❌ Sensitive to distance scaling | $k$ (neighbors), metric (Euclidean/Cosine) |
| **Naive Bayes** | Generative | Conditional independence given class label | $O(n d)$ | $O(c \cdot d)$ | ✅ Robust | Laplace smoothing $\alpha$ |
| **K-Means** | Clustering | Spherical clusters of similar size and density | $O(k \cdot n \cdot d \cdot I)$ | $O(k \cdot d)$ | ❌ Very sensitive (mean affected by outliers) | $k$ (clusters), `init` (k-means++) |
| **PCA** | Dimensionality Reduction | Linear relationships, high variance = high information | $O(\min(d^3, n^3))$ | $O(d \cdot k)$ | ❌ Sensitive to scaling and outliers | `n_components` |

---

## 2. Essential Mathematical Formulas

### Logistic Regression & Cross-Entropy
- **Sigmoid**:
  $$\sigma(z) = \frac{1}{1 + e^{-z}}, \quad \frac{\partial \sigma}{\partial z} = \sigma(z)(1 - \sigma(z))$$
- **Binary Cross-Entropy Loss**:
  $$\mathcal{L}(\mathbf{w}) = -\frac{1}{n}\sum_{i=1}^n \left[ y_i \log(\hat{y}_i) + (1 - y_i)\log(1 - \hat{y}_i) \right]$$
- **Gradient**:
  $$\nabla_{\mathbf{w}} \mathcal{L} = \frac{1}{n} X^T (\mathbf{\hat{y}} - \mathbf{y})$$

### Ridge vs Lasso Regression
- **Ridge (L2)**:
  $$\min_{\mathbf{w}} \|y - X\mathbf{w}\|_2^2 + \lambda \|\mathbf{w}\|_2^2 \implies \mathbf{w}^* = (X^T X + \lambda I)^{-1} X^T y$$
- **Lasso (L1)**:
  $$\min_{\mathbf{w}} \|y - X\mathbf{w}\|_2^2 + \lambda \|\mathbf{w}\|_1 \implies \text{Soft-Thresholding update}$$

### Decision Tree Splitting Criteria
- **Gini Impurity**:
  $$\text{Gini}(S) = 1 - \sum_{i=1}^C p_i^2$$
- **Entropy**:
  $$H(S) = -\sum_{i=1}^C p_i \log_2(p_i)$$
- **Information Gain**:
  $$\text{IG}(S, A) = H(S) - \sum_{v \in \text{Values}(A)} \frac{|S_v|}{|S|} H(S_v)$$

### XGBoost Objective Function
$$\text{Obj}^{(t)} \approx \sum_{i=1}^n \left[ g_i f_t(\mathbf{x}_i) + \frac{1}{2} h_i f_t^2(\mathbf{x}_i) \right] + \gamma T + \frac{1}{2}\lambda \sum_{j=1}^T w_j^2$$
Where:
- First order gradient: $g_i = \partial_{\hat{y}^{(t-1)}} \ell(y_i, \hat{y}^{(t-1)})$
- Second order Hessian: $h_i = \partial_{\hat{y}^{(t-1)}}^2 \ell(y_i, \hat{y}^{(t-1)})$
- Optimal leaf weight: $w_j^* = -\frac{\sum_{i \in I_j} g_i}{\sum_{i \in I_j} h_i + \lambda}$

---

## 3. Metric Decision Matrix

| Problem Scenario | Preferred Metric | Avoid Metric | Why? |
| :--- | :--- | :--- | :--- |
| **Balanced Binary Classification** | ROC-AUC, Accuracy, F1 | - | Classes are balanced; overall discrimination curve is representative. |
| **Fraud Detection / Rare Disease (< 1% positives)** | PR-AUC (Average Precision), Recall@K, Precision@K | Accuracy, ROC-AUC | A naive model predicting all 0s gets 99% accuracy. ROC-AUC can be 0.95+ due to huge True Negatives masking false alarms. |
| **Spam Filter (Cost of false positive is high)** | Precision, $F_{0.5}$ | Recall | Dropping a legitimate email in spam is much worse than letting a spam email slip into inbox. |
| **Cancer Screening (Cost of false negative is catastrophic)** | Recall (Sensitivity), $F_2$ | Precision | Missing a diseased patient is fatal; false alarms can be triaged with secondary tests. |
| **Probabilistic Predictions (Risk Assessment)** | Log-Loss, Brier Score | Accuracy | Tests if predicted probabilities match true observed empirical frequencies (calibration). |
