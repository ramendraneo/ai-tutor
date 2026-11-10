# 🎯 ML Interview Grill Questions & Scenarios

Use these questions during `grill me` sessions to rigorously test ML mastery.

---

## 1. Linear Models & Optimization

### [Easy]
1. *Why does Logistic Regression output probabilities between 0 and 1, and what is the relationship between the log-odds and the linear predictor?*
2. *What is the difference between Batch Gradient Descent, Stochastic Gradient Descent (SGD), and Mini-batch Gradient Descent? What are the trade-offs in memory and convergence?*

### [Medium]
3. *Why does L1 regularization lead to sparse weights while L2 leads to small non-zero weights? Explain geometrically using contour plots and constraint boundaries.*
4. *Can you derive the binary cross-entropy loss function starting from the Bernoulli likelihood function?*
5. *Why is feature scaling essential for Gradient Descent, SVM, and KNN, but does not affect Decision Trees?*

### [Hard]
6. *Suppose your dataset has two collinear features $x_1 \approx x_2$. How will this affect: (a) Ordinary Least Squares, (b) Ridge Regression, and (c) Lasso Regression?*
7. *Explain why Adam optimizer uses bias correction terms $(\frac{\hat{m}_t}{1 - \beta_1^t})$ in its first iterations. What would happen without them?*

---

## 2. Tree-Based Models & Ensembles

### [Easy]
1. *Explain the difference between Bagging and Boosting in plain English.*
2. *How does Random Forest reduce variance without increasing bias compared to an individual decision tree?*

### [Medium]
3. *What is Out-Of-Bag (OOB) error in Random Forest? Why is it mathematically equivalent to validation on a test set, and what fraction of data is OOB on average?*
   *(Hint: $\lim_{n \to \infty} (1 - \frac{1}{n})^n = \frac{1}{e} \approx 0.368$)*
4. *How does Gradient Boosted Decision Trees (GBDT) handle arbitrary loss functions? Explain the concept of "pseudo-residuals".*
5. *How does XGBoost prevent overfitting compared to standard GBDT? Mention at least 3 algorithmic differences.*

### [Hard]
6. *LightGBM uses "leaf-wise" tree growth while XGBoost historically used "depth-wise" (level-wise). What are the memory, speed, and overfitting implications?*
7. *How does CatBoost's "Ordered Boosting" mechanism solve the target leakage problem inherent in classical mean-target encoding?*

---

## 3. SVM, Kernels & Distance-Based

### [Medium]
1. *What are Support Vectors in an SVM? If you delete all data points that are not support vectors and retrain the SVM, does the decision boundary change? Why or why not?*
2. *Explain the "Kernel Trick". How does it allow SVM to find non-linear decision boundaries without explicitly computing coordinates in the high-dimensional space?*
3. *What is the difference between hard-margin and soft-margin SVM? What is the physical role of the hyperparameter $C$?*

### [Hard]
4. *What happens to an SVM with an RBF kernel when $\gamma \to \infty$? What happens when $\gamma \to 0$?*
5. *Why does K-Nearest Neighbors suffer from the "Curse of Dimensionality"? What happens to the ratio of distance between the nearest and farthest neighbor as dimensions approach infinity?*

---

## 4. Unsupervised Learning & Dimensionality Reduction

### [Medium]
1. *Why is K-Means clustering sensitive to initial centroid placement? How does K-Means++ solve this problem?*
2. *Can K-Means find clusters with non-spherical shapes (e.g. concentric circles or crescent moons)? If not, which clustering algorithm should you use?*
3. *What is the objective function of PCA? Explain the difference between finding eigenvectors of the sample covariance matrix and computing SVD on the centered data matrix.*

### [Hard]
4. *Explain the "crowding problem" in t-SNE and why replacing the Gaussian distribution with a Student-t distribution in the low-dimensional embedding space resolves it.*
5. *Why can't you use PCA to transform unseen test data points if you didn't center them using the training mean? What kind of data leakage happens if you fit PCA on train + test combined?*

---

## 5. Metrics & Real-World Debugging Scenarios

### [Scenario 1: Fraud Detection]
*You train a model on 1,000,000 transactions where only 500 are fraudulent (0.05% positive rate). Your team lead says: "The model achieved 99.9% accuracy and 0.94 ROC-AUC, ship it!"*
- *Question: Why is this evaluation deeply flawed? What metrics would you show to demonstrate whether this model actually catches fraud?*

### [Scenario 2: Train/Validation Divergence]
*Your training loss is steadily decreasing to near zero, but validation loss decreases initially, then plateaus and starts increasing.*
- *Question: Diagnose the exact phenomenon. Give 4 concrete remediation strategies ranked from simplest to most architectural.*

### [Scenario 3: Model Calibration]
*You have a deployed binary classification model where the output probability is used to price insurance policies. The model has a great ROC-AUC of 0.88, but the business is losing money on payouts.*
- *Question: What is likely wrong with the model's outputs? How do you test for calibration and how would you fix it using Platt Scaling or Isotonic Regression?*
