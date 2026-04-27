"""Extract solver state from buffer for conditional flow."""
from __future__ import annotations

from collections import Counter, defaultdict

from flowcurriculum_r0.buffer import TaskBuffer
from flowcurriculum_r0.schemas.solver_state import SolverState


def extract_solver_state(
    buffer: TaskBuffer,
    round_id: int,
    solver_id: str = "solver-v0",
    lookback_rounds: int = 1,
) -> SolverState:
    """Extract solver state h_t from buffer at given round."""
    # Load executions up to current round
    all_executions = [
        ex for ex in buffer.executions.load()
        if ex.round_id <= round_id and ex.solver_id == solver_id
    ]

    if not all_executions:
        return _empty_state(solver_id, round_id)

    # Current round performance
    current_execs = [ex for ex in all_executions if ex.round_id == round_id]
    overall_accuracy = sum(ex.success for ex in current_execs) / len(current_execs) if current_execs else 0.0

    # Recent performance (last N rounds)
    recent_execs = [ex for ex in all_executions if ex.round_id > round_id - lookback_rounds]
    recent_success_rate = sum(ex.success for ex in recent_execs) / len(recent_execs) if recent_execs else 0.0

    # Error distribution
    error_counts = Counter(ex.error_type.value for ex in current_execs if not ex.success)

    # Domain performance
    tasks = {t.task_id: t for t in buffer.tasks.load() if t.round_id <= round_id}
    blueprints = {bp.task_id: bp for bp in buffer.blueprints.load() if bp.round_id <= round_id}

    domain_stats = defaultdict(lambda: {"success": 0, "total": 0})
    depth_stats = defaultdict(lambda: {"success": 0, "total": 0})

    for ex in current_execs:
        if ex.task_id in blueprints:
            bp = blueprints[ex.task_id]
            domain_stats[bp.domain]["total"] += 1
            depth_stats[str(bp.call_depth)]["total"] += 1
            if ex.success:
                domain_stats[bp.domain]["success"] += 1
                depth_stats[str(bp.call_depth)]["success"] += 1

    domain_accuracy = {
        domain: stats["success"] / stats["total"] if stats["total"] > 0 else 0.0
        for domain, stats in domain_stats.items()
    }
    depth_accuracy = {
        depth: stats["success"] / stats["total"] if stats["total"] > 0 else 0.0
        for depth, stats in depth_stats.items()
    }

    # Learning dynamics
    prev_execs = [ex for ex in all_executions if ex.round_id == round_id - 1]
    prev_accuracy = sum(ex.success for ex in prev_execs) / len(prev_execs) if prev_execs else 0.0
    improvement_rate = overall_accuracy - prev_accuracy

    # Saturation indicator (simple heuristic: high accuracy + low improvement)
    saturation_indicator = overall_accuracy * (1.0 - max(0.0, improvement_rate))

    return SolverState(
        solver_id=solver_id,
        round_id=round_id,
        overall_accuracy=overall_accuracy,
        recent_success_rate=recent_success_rate,
        error_counts=dict(error_counts),
        domain_accuracy=domain_accuracy,
        depth_accuracy=depth_accuracy,
        improvement_rate=improvement_rate,
        saturation_indicator=saturation_indicator,
    )


def _empty_state(solver_id: str, round_id: int) -> SolverState:
    """Return empty solver state."""
    return SolverState(
        solver_id=solver_id,
        round_id=round_id,
        overall_accuracy=0.0,
        recent_success_rate=0.0,
        error_counts={},
        domain_accuracy={},
        depth_accuracy={},
        improvement_rate=0.0,
        saturation_indicator=0.0,
    )
