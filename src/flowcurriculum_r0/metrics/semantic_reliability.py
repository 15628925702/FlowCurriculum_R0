"""Semantic reliability metric for curriculum evaluation."""
from __future__ import annotations


def compute_semantic_reliability(
    error_counts_by_round: dict[str, dict[str, int]],
) -> float:
    """Compute semantic reliability: 1 - (semantic error rate).

    Semantic errors indicate the curriculum is pushing into fragile regions.
    Higher reliability means fewer semantic errors over time.

    Args:
        error_counts_by_round: Round -> error type -> count

    Returns:
        Semantic reliability score (0-1, higher is better)
    """
    if not error_counts_by_round:
        return 1.0

    rounds = sorted(int(r) for r in error_counts_by_round.keys())
    if not rounds:
        return 1.0

    # Compute semantic error rate in last round
    last_round = str(rounds[-1])
    last_errors = error_counts_by_round[last_round]

    total_errors = sum(last_errors.values())
    if total_errors == 0:
        return 1.0

    semantic_errors = last_errors.get("semantic", 0)
    semantic_rate = semantic_errors / total_errors

    # Reliability = 1 - semantic_rate
    return 1.0 - semantic_rate
