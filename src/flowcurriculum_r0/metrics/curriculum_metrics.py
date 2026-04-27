"""Curriculum-centric metrics for evaluation."""
from __future__ import annotations


def compute_learning_gain_efficiency(
    accuracy_by_round: dict[str, float],
    total_probes: int,
) -> float:
    """Compute learning gain per unit probing cost.

    E_t = (learning gain at round t) / (number of Solver probes at round t)

    Higher is better: more learning per probe.
    """
    if not accuracy_by_round or total_probes == 0:
        return 0.0

    rounds = sorted(int(r) for r in accuracy_by_round.keys())
    if len(rounds) < 2:
        return 0.0

    # Compute total learning gain
    initial_acc = accuracy_by_round[str(rounds[0])]
    final_acc = accuracy_by_round[str(rounds[-1])]
    total_gain = final_acc - initial_acc

    # Efficiency = gain / probes
    return total_gain / total_probes if total_probes > 0 else 0.0


def compute_saturation_delay(
    accuracy_by_round: dict[str, float],
    saturation_threshold: float = 0.95,
) -> int:
    """Compute rounds until saturation.

    Saturation = when accuracy >= threshold.
    Higher delay means curriculum keeps improving longer.
    """
    if not accuracy_by_round:
        return 0

    rounds = sorted(int(r) for r in accuracy_by_round.keys())

    for round_id in rounds:
        if accuracy_by_round[str(round_id)] >= saturation_threshold:
            return round_id

    # Not saturated yet
    return len(rounds) + 1


def compute_coverage_diversity(
    domain_counts: dict[str, int],
) -> float:
    """Compute domain coverage diversity (entropy)."""
    if not domain_counts:
        return 0.0

    total = sum(domain_counts.values())
    if total == 0:
        return 0.0

    import math
    entropy = 0.0
    for count in domain_counts.values():
        if count > 0:
            p = count / total
            entropy -= p * math.log2(p)

    return entropy


def compute_error_shift_profile(
    error_counts_by_round: dict[str, dict[str, int]],
) -> dict[str, float]:
    """Compute how error distribution shifts across rounds.

    Returns change in error type proportions.
    """
    if not error_counts_by_round:
        return {}

    rounds = sorted(int(r) for r in error_counts_by_round.keys())
    if len(rounds) < 2:
        return {}

    first_round = str(rounds[0])
    last_round = str(rounds[-1])

    first_errors = error_counts_by_round[first_round]
    last_errors = error_counts_by_round[last_round]

    # Compute proportions
    first_total = sum(first_errors.values()) or 1
    last_total = sum(last_errors.values()) or 1

    error_types = set(first_errors.keys()) | set(last_errors.keys())

    shifts = {}
    for error_type in error_types:
        first_prop = first_errors.get(error_type, 0) / first_total
        last_prop = last_errors.get(error_type, 0) / last_total
        shifts[error_type] = last_prop - first_prop

    return shifts
