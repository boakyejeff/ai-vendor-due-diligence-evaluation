"""Shared rubric engine, built once and reused across the three Batch 14
follow-up projects (eval-kit, practitioner-vetting-scorecard,
ai-vendor-due-diligence-eval).

Stdlib plus numpy only. No external data. Every project feeds this engine
synthetic records and a written rubric; the engine returns weighted scores,
rankings, failure counts, and drift deltas so the three projects score the
same way instead of each inventing its own arithmetic.
"""
import numpy as np


def weighted_score(criteria, weights):
    """Weighted mean of criterion scores (0 to 100 scale)."""
    total_w = sum(weights[k] for k in criteria)
    return sum(criteria[k] * weights[k] for k in criteria) / total_w


def rank_desc(scores):
    """Return indices sorted by score, highest first."""
    return sorted(range(len(scores)), key=lambda i: -scores[i])


def spearman(x, y):
    """Spearman rank correlation, computed with numpy ranks."""
    def ranks(v):
        order = np.argsort(np.argsort(v))
        return order.astype(float)
    rx, ry = ranks(np.asarray(x, dtype=float)), ranks(np.asarray(y, dtype=float))
    if rx.std() == 0 or ry.std() == 0:
        return 0.0
    return float(np.corrcoef(rx, ry)[0, 1])


def failure_counts(records, key="failures"):
    """Count taxonomy tags across records; one record can carry several."""
    counts = {}
    for rec in records:
        for tag in rec.get(key, []):
            counts[tag] = counts.get(tag, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: -kv[1]))


def drift_delta(before, after):
    """Per-key change between two runs (after minus before)."""
    return {k: round(after[k] - before[k], 2) for k in before if k in after}


def cohen_kappa(a, b):
    """Cohen kappa for two binary decision lists."""
    a, b = np.asarray(a, dtype=int), np.asarray(b, dtype=int)
    n = len(a)
    agree = float((a == b).mean())
    pa, pb = a.mean(), b.mean()
    expected = pa * pb + (1 - pa) * (1 - pb)
    if expected >= 1.0:
        return 1.0
    return float((agree - expected) / (1 - expected))
