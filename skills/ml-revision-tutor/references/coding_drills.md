# 💻 Machine Learning From-Scratch Coding Drills

Use these drills during `code drill [algorithm]` sessions to verify algorithmic implementation skills in Python and NumPy.

---

## Drill 1: Vectorized Logistic Regression with L2 Regularization

### Prompt
Implement a `LogisticRegression` class in pure Python and NumPy with:
- `fit(X, y)` using vectorized gradient descent with learning rate $\alpha$, epochs, and L2 penalty $\lambda$.
- `predict_proba(X)` returning probability estimates.
- `predict(X, threshold=0.5)` returning binary labels 0 or 1.

```python
import numpy as np

class LogisticRegressionFromScratch:
    def __init__(self, lr=0.01, epochs=1000, reg_lambda=0.01):
        self.lr = lr
        self.epochs = epochs
        self.reg_lambda = reg_lambda
        self.weights = None
        self.bias = None

    def _sigmoid(self, z):
        # Numerically stable sigmoid
        return np.where(z >= 0, 
                        1 / (1 + np.exp(-z)), 
                        np.exp(z) / (1 + np.exp(z)))

    def fit(self, X, y):
        n_samples, n_features = X.shape
        self.weights = np.zeros(n_features)
        self.bias = 0.0

        for _ in range(self.epochs):
            linear_model = np.dot(X, self.weights) + self.bias
            y_pred = self._sigmoid(linear_model)

            # Gradients with L2 regularization on weights (never penalize bias)
            dw = (1 / n_samples) * np.dot(X.T, (y_pred - y)) + (self.reg_lambda / n_samples) * self.weights
            db = (1 / n_samples) * np.sum(y_pred - y)

            self.weights -= self.lr * dw
            self.bias -= self.lr * db

    def predict_proba(self, X):
        linear_model = np.dot(X, self.weights) + self.bias
        return self._sigmoid(linear_model)

    def predict(self, X, threshold=0.5):
        return (self.predict_proba(X) >= threshold).astype(int)
```

---

## Drill 2: K-Means Clustering with K-Means++ Initialization

### Key Implementation Details:
1. **K-Means++ initialization**:
   - Choose first centroid uniformly at random from dataset.
   - For each subsequent centroid, compute distance $D(x)$ from each point to nearest already-chosen centroid.
   - Select next centroid with probability proportional to $D(x)^2$.
2. **Assignment Step**: Assign each data point to the nearest centroid.
3. **Update Step**: Recompute centroids as the mean of assigned points.
4. **Stopping Condition**: Stop when centroid shift is smaller than `tol` or `max_iter` reached.

```python
import numpy as np

class KMeansFromScratch:
    def __init__(self, k=3, max_iter=300, tol=1e-4):
        self.k = k
        self.max_iter = max_iter
        self.tol = tol
        self.centroids = None

    def _init_centroids_pp(self, X):
        n_samples = X.shape[0]
        centroids = [X[np.random.choice(n_samples)]]

        for _ in range(1, self.k):
            # Distances squared to closest existing centroid
            dist_sq = np.array([min(np.sum((x - c)**2) for c in centroids) for x in X])
            probs = dist_sq / np.sum(dist_sq)
            next_idx = np.random.choice(n_samples, p=probs)
            centroids.append(X[next_idx])

        return np.array(centroids)

    def fit(self, X):
        self.centroids = self._init_centroids_pp(X)

        for _ in range(self.max_iter):
            # Compute Euclidean distances to all centroids: shape (n_samples, k)
            distances = np.linalg.norm(X[:, np.newaxis] - self.centroids, axis=2)
            labels = np.argmin(distances, axis=1)

            # Recompute centroids
            new_centroids = np.array([X[labels == j].mean(axis=0) if np.sum(labels == j) > 0 
                                      else self.centroids[j] for j in range(self.k)])

            if np.linalg.norm(new_centroids - self.centroids) < self.tol:
                break
            self.centroids = new_centroids

        return self

    def predict(self, X):
        distances = np.linalg.norm(X[:, np.newaxis] - self.centroids, axis=2)
        return np.argmin(distances, axis=1)
```

---

## Drill 3: Best Split Finder for Decision Tree (Gini Impurity)

### Prompt
Given a continuous feature vector `X_col` and class labels `y`, find the threshold that maximizes Gini Gain in $O(n \log n)$ time.

```python
import numpy as np

def best_split_gini(X_col, y):
    """
    Find best split threshold for a single feature in O(n log n).
    """
    n = len(y)
    if n <= 1:
        return None, 0.0

    # Sort feature and labels together
    sorted_indices = np.argsort(X_col)
    X_sorted, y_sorted = X_col[sorted_indices], y[sorted_indices]

    classes = np.unique(y)
    
    # Track class counts on left and right sides of candidate split
    left_counts = {c: 0 for c in classes}
    right_counts = {c: np.sum(y_sorted == c) for c in classes}

    current_gini = 1.0 - sum((cnt / n)**2 for cnt in right_counts.values())

    best_gain = 0.0
    best_thresh = None

    for i in range(n - 1):
        c = y_sorted[i]
        left_counts[c] += 1
        right_counts[c] -= 1

        # Skip duplicate values
        if X_sorted[i] == X_sorted[i + 1]:
            continue

        n_l = i + 1
        n_r = n - n_l

        gini_left = 1.0 - sum((left_counts[c] / n_l)**2 for c in classes)
        gini_right = 1.0 - sum((right_counts[c] / n_r)**2 for c in classes)

        weighted_gini = (n_l / n) * gini_left + (n_r / n) * gini_right
        gain = current_gini - weighted_gini

        if gain > best_gain:
            best_gain = gain
            best_thresh = (X_sorted[i] + X_sorted[i + 1]) / 2.0

    return best_thresh, best_gain
```
