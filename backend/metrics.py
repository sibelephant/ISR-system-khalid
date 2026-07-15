"""
backend/metrics.py
Pure-Python IR evaluation metrics. No Flask dependency — usable standalone.
"""
import math


def precision_at_k(retrieved: list, relevant: set, k: int) -> float:
    """Fraction of the top-k retrieved documents that are relevant."""
    if k <= 0:
        return 0.0
    top_k = retrieved[:k]
    hits = sum(1 for pid in top_k if pid in relevant)
    return hits / k


def recall(retrieved: list, relevant: set) -> float:
    """Fraction of all relevant documents that appear in the retrieved list."""
    if not relevant:
        return 0.0
    hits = sum(1 for pid in retrieved if pid in relevant)
    return hits / len(relevant)


def f1(precision_val: float, recall_val: float) -> float:
    """Harmonic mean of precision and recall."""
    denom = precision_val + recall_val
    return 2 * precision_val * recall_val / denom if denom else 0.0


def average_precision(retrieved: list, relevant: set) -> float:
    """
    Average Precision (AP): precision computed at each rank where a
    relevant document is found, then averaged over all relevant documents.
    """
    if not relevant:
        return 0.0
    ap, hits = 0.0, 0
    for rank, pid in enumerate(retrieved, start=1):
        if pid in relevant:
            hits += 1
            ap += hits / rank
    return ap / len(relevant)


def ndcg_at_k(retrieved: list, relevant: set, k: int) -> float:
    """
    Normalised Discounted Cumulative Gain at rank k.
    Binary relevance: 1 if relevant, 0 otherwise.
    """
    def _dcg(ids: list, k: int) -> float:
        return sum(
            (1 if pid in relevant else 0) / math.log2(i + 2)
            for i, pid in enumerate(ids[:k])
        )

    actual_dcg = _dcg(retrieved, k)
    ideal_dcg = sum(
        1 / math.log2(i + 2)
        for i in range(min(len(relevant), k))
    )
    return actual_dcg / ideal_dcg if ideal_dcg else 0.0


def evaluate_query(retrieved_ids: list, relevant_ids: set) -> dict:
    """
    Compute all standard metrics for a single query.
    Returns a dict with p_at_5, p_at_10, recall, f1, ap, ndcg_at_10.
    """
    p5   = precision_at_k(retrieved_ids, relevant_ids, 5)
    p10  = precision_at_k(retrieved_ids, relevant_ids, 10)
    rec  = recall(retrieved_ids, relevant_ids)
    f1_  = f1(p10, rec)
    ap   = average_precision(retrieved_ids, relevant_ids)
    ndcg = ndcg_at_k(retrieved_ids, relevant_ids, 10)
    return {
        'p_at_5':     round(p5,   4),
        'p_at_10':    round(p10,  4),
        'recall':     round(rec,  4),
        'f1':         round(f1_,  4),
        'ap':         round(ap,   4),
        'ndcg_at_10': round(ndcg, 4),
    }


def mean_metrics(per_query: list[dict]) -> dict:
    """Aggregate per-query metrics into a summary dict."""
    n = len(per_query)
    if n == 0:
        return {}
    return {
        'mean_p_at_5': round(sum(q['p_at_5'] for q in per_query) / n, 4),
        'mean_p10': round(sum(q['p_at_10'] for q in per_query) / n, 4),
        'mean_recall': round(sum(q['recall'] for q in per_query) / n, 4),
        'mean_f1': round(sum(q['f1'] for q in per_query) / n, 4),
        'map': round(sum(q['ap'] for q in per_query) / n, 4),
        'mean_ndcg_at_10': round(sum(q['ndcg_at_10'] for q in per_query) / n, 4),
    }
