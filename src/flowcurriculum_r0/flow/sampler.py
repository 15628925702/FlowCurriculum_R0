from __future__ import annotations

from collections import defaultdict
from dataclasses import replace
from itertools import cycle, islice

from flowcurriculum_r0.blueprint import BlueprintEncoder
from flowcurriculum_r0.flow.conditional_velocity import ConditionalVelocityField
from flowcurriculum_r0.flow.linear_velocity import LinearVelocityField
from flowcurriculum_r0.schemas import FlowTrainingRecord, SolverState, TaskBlueprint


def sample_frontier_blueprints(
    frontier_pool: list[tuple[TaskBlueprint, float]],
    count: int,
    round_id: int,
    diversify_by: str | None = None,
) -> list[TaskBlueprint]:
    """Return deterministic frontier blueprint samples for the scaffold version."""

    if not frontier_pool or count <= 0:
        return []
    ordered_pool = _diversify_pool(frontier_pool, diversify_by)
    samples = []
    for idx, (blueprint, _) in enumerate(islice(cycle(ordered_pool), count)):
        samples.append(
            replace(
                blueprint,
                task_id=f"flow-bp-r{round_id}-{idx:04d}",
                round_id=round_id,
            )
        )
    return samples


def _diversify_pool(
    frontier_pool: list[tuple[TaskBlueprint, float]],
    diversify_by: str | None,
) -> list[tuple[TaskBlueprint, float]]:
    if not diversify_by:
        return frontier_pool
    if diversify_by != "domain":
        raise ValueError(f"Unsupported frontier replay diversify_by: {diversify_by}")
    buckets: dict[str, list[tuple[TaskBlueprint, float]]] = defaultdict(list)
    for item in frontier_pool:
        buckets[item[0].domain].append(item)
    ordered = []
    domain_cycle = sorted(buckets)
    max_bucket_size = max(len(items) for items in buckets.values())
    for idx in range(max_bucket_size):
        for domain in domain_cycle:
            if idx < len(buckets[domain]):
                ordered.append(buckets[domain][idx])
    return ordered


def sample_flow_guided_blueprints(
    source_pool: list[tuple[TaskBlueprint, float]],
    frontier_pool: list[tuple[TaskBlueprint, float]],
    velocity_field: LinearVelocityField | ConditionalVelocityField,
    count: int,
    round_id: int,
    step_size: float = 0.5,
    integration_steps: int = 1,
    diversify_by: str | None = None,
    matching_strategy: str = "greedy",
    diversity_weight: float = 1.0,
    solver_state: SolverState | None = None,
) -> list[TaskBlueprint]:
    if not source_pool or not frontier_pool or count <= 0:
        return []
    if diversify_by not in {None, "domain"}:
        raise ValueError(f"Unsupported flow-guided diversify_by: {diversify_by}")
    if matching_strategy not in {"greedy", "diversity_aware", "nearest"}:
        raise ValueError(f"Unsupported matching_strategy: {matching_strategy}")

    samples = []
    latent_dim = velocity_field.output_dim if hasattr(velocity_field, 'output_dim') else velocity_field.latent_dim
    encoder = BlueprintEncoder(latent_dim=latent_dim)
    frontier_candidates = [
        (blueprint, encoder.encode(blueprint)) for blueprint, _ in frontier_pool
    ]

    if matching_strategy == "diversity_aware":
        matched_domains: dict[str, int] = {}
        matched_depths: dict[int, int] = {}
        for idx, (source_blueprint, _) in enumerate(islice(cycle(source_pool), count)):
            guided_latent = _integrate_guided_latent(
                source_blueprint,
                velocity_field,
                encoder,
                step_size,
                integration_steps,
                solver_state,
            )[-1]
            matched = _match_frontier_candidate_diversity_aware(
                guided_latent,
                frontier_candidates,
                matched_domains,
                matched_depths,
                diversity_weight,
            )[0]
            matched_domains[matched.domain] = matched_domains.get(matched.domain, 0) + 1
            matched_depths[matched.call_depth] = matched_depths.get(matched.call_depth, 0) + 1
            matched_domains[f"menu_{matched.menu_size}"] = matched_domains.get(f"menu_{matched.menu_size}", 0) + 1
            matched_domains[f"constraint_{matched.constraint_count}"] = matched_domains.get(f"constraint_{matched.constraint_count}", 0) + 1
            samples.append(
                replace(
                    matched,
                    task_id=f"flow-guided-r{round_id}-{idx:04d}",
                    round_id=round_id,
                )
            )
    elif matching_strategy == "nearest":
        for idx, (source_blueprint, _) in enumerate(islice(cycle(source_pool), count)):
            guided_latent = _integrate_guided_latent(
                source_blueprint,
                velocity_field,
                encoder,
                step_size,
                integration_steps,
                solver_state,
            )[-1]
            matched = min(
                frontier_candidates,
                key=lambda item: _latent_distance(guided_latent, item[1]),
            )[0]
            samples.append(
                replace(
                    matched,
                    task_id=f"flow-guided-r{round_id}-{idx:04d}",
                    round_id=round_id,
                )
            )
    else:
        used_domains: set[str] = set()
        for idx, (source_blueprint, _) in enumerate(islice(cycle(source_pool), count)):
            guided_latent = _integrate_guided_latent(
                source_blueprint,
                velocity_field,
                encoder,
                step_size,
                integration_steps,
                solver_state,
            )[-1]
            matched = _match_frontier_candidate(
                guided_latent,
                frontier_candidates,
                used_domains,
                diversify_by,
            )[0]
            used_domains.add(matched.domain)
            samples.append(
                replace(
                    matched,
                    task_id=f"flow-guided-r{round_id}-{idx:04d}",
                    round_id=round_id,
                )
            )
    return samples


def _match_frontier_candidate(
    guided_latent: list[float],
    frontier_candidates: list[tuple[TaskBlueprint, list[float]]],
    used_domains: set[str],
    diversify_by: str | None,
) -> tuple[TaskBlueprint, list[float]]:
    candidates = frontier_candidates
    if diversify_by == "domain":
        fresh_domain_candidates = [
            candidate for candidate in frontier_candidates if candidate[0].domain not in used_domains
        ]
        if fresh_domain_candidates:
            candidates = fresh_domain_candidates
        elif len(used_domains) >= len({candidate[0].domain for candidate in frontier_candidates}):
            used_domains.clear()
    return min(
        candidates,
        key=lambda candidate: _latent_distance(guided_latent, candidate[1]),
    )


def _match_frontier_candidate_diversity_aware(
    guided_latent: list[float],
    frontier_candidates: list[tuple[TaskBlueprint, list[float]]],
    matched_domains: dict[str, int],
    matched_depths: dict[int, int],
    diversity_weight: float,
) -> tuple[TaskBlueprint, list[float]]:
    return min(
        frontier_candidates,
        key=lambda candidate: _adjusted_matching_cost(
            guided_latent, candidate[0], candidate[1], matched_domains, matched_depths, diversity_weight
        ),
    )


def _adjusted_matching_cost(
    guided_latent: list[float],
    frontier: TaskBlueprint,
    frontier_latent: list[float],
    matched_domains: dict[str, int],
    matched_depths: dict[int, int],
    diversity_weight: float,
) -> float:
    distance = _latent_distance(guided_latent, frontier_latent)
    domain_penalty = matched_domains.get(frontier.domain, 0) * diversity_weight
    depth_penalty = matched_depths.get(frontier.call_depth, 0) * diversity_weight * 0.5
    menu_penalty = matched_domains.get(f"menu_{frontier.menu_size}", 0) * diversity_weight * 0.3
    constraint_penalty = matched_domains.get(f"constraint_{frontier.constraint_count}", 0) * diversity_weight * 0.2
    return distance + domain_penalty + depth_penalty + menu_penalty + constraint_penalty


def integrate_flow_guided_latent(
    blueprint: TaskBlueprint,
    velocity_field: LinearVelocityField | ConditionalVelocityField,
    step_size: float = 0.5,
    integration_steps: int = 1,
    solver_state: SolverState | None = None,
) -> list[list[float]]:
    latent_dim = velocity_field.output_dim if hasattr(velocity_field, 'output_dim') else velocity_field.latent_dim
    encoder = BlueprintEncoder(latent_dim=latent_dim)
    return _integrate_guided_latent(
        blueprint,
        velocity_field,
        encoder,
        step_size,
        integration_steps,
        solver_state,
    )


def trajectory_diagnostics(
    source_pool: list[tuple[TaskBlueprint, float]],
    sampled_blueprints: list[TaskBlueprint],
) -> dict[str, float]:
    if not source_pool or not sampled_blueprints:
        return {"mean_guidance_shift": 0.0, "max_guidance_shift": 0.0}
    source_cycle = [blueprint for blueprint, _ in source_pool]
    shifts = []
    for idx, sample in enumerate(sampled_blueprints):
        source = source_cycle[idx % len(source_cycle)]
        shifts.append(_blueprint_distance(source, sample))
    return {
        "mean_guidance_shift": sum(shifts) / len(shifts),
        "max_guidance_shift": max(shifts),
    }


def _integrate_guided_latent(
    blueprint: TaskBlueprint,
    velocity_field: LinearVelocityField | ConditionalVelocityField,
    encoder: BlueprintEncoder,
    step_size: float,
    integration_steps: int,
    solver_state: SolverState | None = None,
) -> list[list[float]]:
    if integration_steps <= 0:
        raise ValueError("integration_steps must be positive")
    current = encoder.encode(blueprint)
    path = [current]
    per_step_size = step_size / integration_steps
    for step_idx in range(integration_steps):
        u = (step_idx + 1) / (integration_steps + 1)
        velocity = _predict_velocity(
            current,
            velocity_field,
            round_id=blueprint.round_id,
            u=u,
            solver_state=solver_state,
        )
        current = [
            value + per_step_size * delta
            for value, delta in zip(current, velocity, strict=True)
        ]
        path.append(current)
    return path


def _predict_velocity(
    latent: list[float],
    velocity_field: LinearVelocityField | ConditionalVelocityField,
    round_id: int,
    u: float,
    solver_state: SolverState | None = None,
) -> list[float]:
    if isinstance(velocity_field, ConditionalVelocityField):
        return velocity_field.predict(latent, u, solver_state)
    feature_record = FlowTrainingRecord(
        sample_id="preview",
        pair_id="preview",
        round_id=round_id,
        u=u,
        z_u=latent,
        target_velocity=[0.0 for _ in latent],
    )
    return velocity_field.predict(feature_record)


def _blueprint_vector(blueprint: TaskBlueprint) -> list[float]:
    return [
        float(blueprint.menu_size),
        float(blueprint.gold_call_count),
        float(blueprint.call_depth),
        float(blueprint.dependency_density),
        float(blueprint.cross_tool_coupling),
        float(blueprint.parameter_graph_width),
        float(blueprint.query_length),
        float(blueprint.constraint_count),
        float(blueprint.lexical_specificity),
        float(blueprint.ambiguity_indicator),
        float(blueprint.grounding_score),
        float(blueprint.parser_robustness),
        float(blueprint.semantic_fragility),
        float(blueprint.repairability),
    ]


def _blueprint_distance(left: TaskBlueprint, right: TaskBlueprint) -> float:
    left_vec = _blueprint_vector(left)
    right_vec = _blueprint_vector(right)
    return _latent_distance(left_vec, right_vec)


def _latent_distance(left: list[float], right: list[float]) -> float:
    return sum((a - b) ** 2 for a, b in zip(left, right, strict=True)) ** 0.5
