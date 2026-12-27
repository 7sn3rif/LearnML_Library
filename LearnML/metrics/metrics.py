import numpy as np

#regression metrics
def mean_squared_error(y_true, y_pred):
    return np.mean((y_true - y_pred) ** 2)

def root_mean_squared_error(y_true, y_pred):
    return np.sqrt(mean_squared_error(y_true, y_pred))

def mean_absolute_error(y_true, y_pred):
    return np.mean(np.abs(y_true - y_pred))

def r2_score(y_true, y_pred):
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    return 1 - (ss_res / ss_tot)


def regression_report(y_true, y_pred):
    print(f"Mean Squared Error: {mean_squared_error(y_true, y_pred)}")
    print(f"Root Mean Squared Error: {root_mean_squared_error(y_true, y_pred)}")
    print(f"Mean Absolute Error: {mean_absolute_error(y_true, y_pred)}")
    print(f"R^2 Score: {r2_score(y_true, y_pred)}")

#classification metrics

def accuracy_score(y_true, y_pred):
    return np.mean(y_true == y_pred)


def precision_score(y_true, y_pred):
    tp = np.sum((y_true == 1) & (y_pred == 1))
    fp = np.sum((y_true == 0) & (y_pred == 1))
    return tp / (tp + fp) if (tp + fp) > 0 else 0


def recall_score(y_true, y_pred):
    tp = np.sum((y_true == 1) & (y_pred == 1))
    fn = np.sum((y_true == 1) & (y_pred == 0))
    return tp / (tp + fn) if (tp + fn) > 0 else 0


def f1_score(y_true, y_pred):
    precision = precision_score(y_true, y_pred)
    recall = recall_score(y_true, y_pred)
    return 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0


def classification_report(y_true, y_pred):
    print(f"Accuracy: {accuracy_score(y_true, y_pred)}")
    print(f"Precision: {precision_score(y_true, y_pred)}")
    print(f"Recall: {recall_score(y_true, y_pred)}")
    print(f"F1 Score: {f1_score(y_true, y_pred)}")
















# clustering metrics

def _comb2(n):
    return n * (n - 1) / 2.0


def adjusted_rand_score(labels_true, labels_pred):
    labels_true = np.asarray(labels_true)
    labels_pred = np.asarray(labels_pred)

    if labels_true.ndim != 1 or labels_pred.ndim != 1:
        raise ValueError("labels_true and labels_pred must be 1D arrays.")
    if labels_true.shape != labels_pred.shape:
        raise ValueError("labels_true and labels_pred must have the same shape.")

    n_samples = labels_true.shape[0]
    if n_samples <= 1:
        return 0.0

    _, true_idx = np.unique(labels_true, return_inverse=True)
    _, pred_idx = np.unique(labels_pred, return_inverse=True)

    n_true = true_idx.max() + 1
    n_pred = pred_idx.max() + 1

    if n_true == 1 and n_pred == 1:
        return 1.0

    contingency = np.bincount(
        true_idx * n_pred + pred_idx, minlength=n_true * n_pred
    ).reshape(n_true, n_pred)

    sum_comb_c = np.sum(_comb2(contingency))
    sum_comb_a = np.sum(_comb2(contingency.sum(axis=1)))
    sum_comb_b = np.sum(_comb2(contingency.sum(axis=0)))

    prod_comb = (sum_comb_a * sum_comb_b) / _comb2(n_samples)
    mean_comb = (sum_comb_a + sum_comb_b) / 2.0
    denom = mean_comb - prod_comb

    if denom == 0:
        return 1.0 if sum_comb_c == mean_comb else 0.0
    return float((sum_comb_c - prod_comb) / denom)


def silhouette_score(X, labels):
    X = np.asarray(X, dtype=float)
    labels = np.asarray(labels)

    if X.ndim != 2:
        raise ValueError(
            f"X must be a 2D array (n_samples, n_features), got shape {X.shape}."
        )
    if labels.ndim != 1 or labels.shape[0] != X.shape[0]:
        raise ValueError(
            f"labels must be 1D with length {X.shape[0]}, got shape {labels.shape}."
        )

    n_samples = X.shape[0]
    _, inverse = np.unique(labels, return_inverse=True)
    n_clusters = inverse.max() + 1

    if n_clusters <= 1 or n_clusters >= n_samples:
        raise ValueError("Number of clusters must be between 2 and n_samples - 1.")

    # Pairwise Euclidean distances: O(N^2 * D)
    diff = X[:, np.newaxis, :] - X[np.newaxis, :, :]
    dist_matrix = np.sqrt(np.sum(diff ** 2, axis=2))

    cluster_masks = [inverse == k for k in range(n_clusters)]
    scores = np.zeros(n_samples, dtype=float)

    for i in range(n_samples):
        own_cluster = inverse[i]
        own_mask = cluster_masks[own_cluster].copy()
        own_mask[i] = False

        if not np.any(own_mask):
            scores[i] = 0.0
            continue

        a_i = np.mean(dist_matrix[i, own_mask])

        b_i = np.inf
        for k in range(n_clusters):
            if k == own_cluster:
                continue
            mask_k = cluster_masks[k]
            if np.any(mask_k):
                mean_dist = np.mean(dist_matrix[i, mask_k])
                if mean_dist < b_i:
                    b_i = mean_dist

        denom = max(a_i, b_i)
        scores[i] = (b_i - a_i) / denom if denom > 0 else 0.0

    return float(np.mean(scores))


def clustering_report(X, labels_pred, labels_true=None):
    print(f"Silhouette Score: {silhouette_score(X, labels_pred)}")
    if labels_true is not None:
        print(f"Adjusted Rand Score: {adjusted_rand_score(labels_true, labels_pred)}")