"""Complete FlowCurriculum-R0 main loop aligned with the blueprint."""
from __future__ import annotations

from collections import defaultdict
from pathlib import Path
from typing import Any

import torch

from flowcurriculum_r0.baseline.llm_generator import LLMGenerator
from flowcurriculum_r0.baseline.llm_solver import LLMSolver
from flowcurriculum_r0.baseline.verifier import SimpleVerifier
from flowcurriculum_r0.blueprint import extract_blueprint
from flowcurriculum_r0.buffer.task_buffer import TaskBuffer
from flowcurriculum_r0.schemas import ErrorType, TaskBlueprint, TaskExecutionRecord, TaskRecord, TaskSpec, ToolCall, ToolSpec
from flowcurriculum_r0.tools.parser import parse_tool_calls
from flowcurriculum_r0.trainer.grpo_trainer import GRPOTrainer
from flowcurriculum_r0.curriculum.blueprint_encoder import BlueprintEncoder
from flowcurriculum_r0.curriculum.difficulty_scorer import DifficultyScorer
from flowcurriculum_r0.curriculum.flow_model import ConditionalFlowModel
from flowcurriculum_r0.curriculum.pool_manager import CurriculumPoolManager
from flowcurriculum_r0.curriculum.flow_sampler import FlowCurriculumSampler


def run_flowcurriculum_complete(
    config: dict[str, Any],
    root: Path,
) -> dict[str, Any]:
    """Run complete FlowCurriculum-R0 per Algorithm 1."""
    buffer_dir = root / config.get("buffer_dir", "data/buffers/flowcurriculum_complete")
    buffer = TaskBuffer(buffer_dir)

    use_tools = bool(config.get("use_tools", False))
    use_flow = bool(config.get("use_flow", True))
    use_pytorch_grpo = bool(config.get("use_pytorch_grpo", True))
    device = torch.device(str(config.get("device", "cpu")))

    api_simulator = None
    if use_tools:
        from flowcurriculum_r0.tools.api_simulator import APISimulator

        api_simulator = APISimulator(seed=config.get("seed", 42))

    generator = LLMGenerator(
        model=config.get("generator_model", "gpt-4"),
        temperature=float(config.get("generator_temperature", 0.7)),
        use_tools=use_tools,
        backend=str(config.get("generator_backend", "api")),
        local_model_path=config.get("local_model_path"),
    )
    solver = LLMSolver(
        model=config.get("solver_model", "gpt-4"),
        temperature=float(config.get("solver_temperature", 0.0)),
        use_tools=use_tools,
        backend=str(config.get("solver_backend", "api")),
        local_model_path=config.get("local_model_path"),
        adapter_path=config.get("initial_adapter_path"),
    )
    if (
        getattr(generator, "backend", None) == "hf_local_base"
        and getattr(solver, "backend", None) == "hf_local_adapter"
        and getattr(solver, "runtime", None) is not None
    ):
        generator.bind_runtime(solver.runtime)

    verifier_config = config.get("verifier", {})
    verifier = SimpleVerifier(
        strict=bool(verifier_config.get("strict", False)),
        failure_rate=float(verifier_config.get("failure_rate", 0.0)),
        use_tools=use_tools,
    )

    latent_dim = int(config.get("latent_dim", 128))
    state_dim = int(config.get("state_dim", 64))
    encoder = BlueprintEncoder(latent_dim=latent_dim)
    scorer = DifficultyScorer(
        latent_dim=latent_dim,
        state_dim=state_dim,
        hidden_dim=int(config.get("scorer_hidden_dim", 256)),
    ).to(device)
    flow_model = ConditionalFlowModel(
        latent_dim=latent_dim,
        state_dim=state_dim,
        hidden_dim=int(config.get("flow_hidden_dim", 256)),
    ).to(device)
    pool_manager = CurriculumPoolManager(
        source_threshold=float(config.get("source_threshold", 0.35)),
        frontier_threshold=float(config.get("frontier_threshold", 0.65)),
        max_pool_size=int(config.get("max_pool_size", 1000)),
    )
    flow_sampler = FlowCurriculumSampler(encoder, scorer, flow_model, pool_manager)

    scorer_optimizer = torch.optim.Adam(
        scorer.parameters(),
        lr=float(config.get("scorer_learning_rate", 1e-3)),
    )
    flow_optimizer = torch.optim.Adam(
        flow_model.parameters(),
        lr=float(config.get("flow_learning_rate", 1e-3)),
    )

    grpo_trainer = GRPOTrainer(
        learning_rate=float(config.get("learning_rate", 1e-5)),
        batch_size=int(config.get("batch_size", 8)),
        num_epochs=int(config.get("grpo_epochs", 1)),
        model_name=str(config.get("grpo_model_name", "sshleifer/tiny-gpt2")),
        prefer_pytorch=use_pytorch_grpo,
    )

    num_rounds = int(config.get("num_rounds", 10))
    tasks_per_round = int(config.get("tasks_per_round", 50))
    warmup_rounds = int(config.get("warmup_rounds", 2))
    flow_batch_limit = int(config.get("flow_batch_limit", 32))
    flow_sampling_steps = int(config.get("flow_sampling_steps", 10))
    min_curriculum_strength = float(config.get("min_curriculum_strength", 0.25))
    max_curriculum_strength = float(config.get("max_curriculum_strength", 0.85))
    enable_repair = bool(config.get("enable_repair", True))
    enable_dedup = bool(config.get("enable_dedup", True))
    run_name = str(config.get("run_name", "flowcurriculum_complete"))
    checkpoint_dir = root / "runs" / run_name / "checkpoints"

    all_task_records: list[TaskRecord] = []
    all_execution_records: list[TaskExecutionRecord] = []
    accepted_entries: list[dict[str, Any]] = []
    all_entries: list[dict[str, Any]] = []  # all tasks with pass@k scores
    accepted_entries_by_round: dict[int, list[dict[str, Any]]] = defaultdict(list)

    round_metrics: list[dict[str, Any]] = []

    for round_id in range(1, num_rounds + 1):
        print(f"\n=== Round {round_id}/{num_rounds} ===")
        solver_state = _compute_solver_state(all_execution_records, state_dim).to(device)

        if round_id <= warmup_rounds or not use_flow or not all_entries:
            print("  [Warm-up] Running original Tool-R0...")
            round_tasks, round_exec_groups = _generate_round_tasks(
                generator=generator,
                solver=solver,
                verifier=verifier,
                api_simulator=api_simulator,
                config=config,
                round_id=round_id,
                tasks_per_round=tasks_per_round,
                use_flow=False,
                flow_sampler=flow_sampler,
                solver_state=solver_state,
                source_latents=None,
                flow_target_time=0.0,
                flow_sampling_steps=flow_sampling_steps,
                enable_repair=enable_repair,
                enable_dedup=enable_dedup,
            )
            flow_metrics = {
                "flow_pairs": 0,
                "flow_loss": 0.0,
                "source_pool": 0,
                "frontier_pool": 0,
                "curriculum_strength": 0.0,
            }
        else:
            print("  [FlowCurriculum] Using flow-guided curriculum...")
            flow_context = _prepare_flow_context(
                all_entries=all_entries,
                solver_state=solver_state,
                device=device,
                encoder=encoder,
                flow_sampler=flow_sampler,
                scorer=scorer,
                flow_model=flow_model,
                scorer_optimizer=scorer_optimizer,
                flow_optimizer=flow_optimizer,
                pool_manager=pool_manager,
                batch_limit=flow_batch_limit,
            )
            curriculum_strength = _compute_curriculum_strength(
                solver_state=solver_state,
                current_round_id=round_id,
                total_rounds=num_rounds,
                warmup_rounds=warmup_rounds,
                min_strength=min_curriculum_strength,
                max_strength=max_curriculum_strength,
            )
            round_tasks, round_exec_groups = _generate_round_tasks(
                generator=generator,
                solver=solver,
                verifier=verifier,
                api_simulator=api_simulator,
                config=config,
                round_id=round_id,
                tasks_per_round=tasks_per_round,
                use_flow=True,
                flow_sampler=flow_sampler,
                solver_state=solver_state,
                source_latents=flow_context["source_latents"],
                flow_target_time=curriculum_strength,
                flow_sampling_steps=flow_sampling_steps,
                enable_repair=enable_repair,
                enable_dedup=enable_dedup,
            )
            flow_metrics = flow_context["metrics"]
            flow_metrics["curriculum_strength"] = curriculum_strength

        round_task_records = []
        round_execution_records = []
        newly_accepted = []
        for task_payload, execution_group in zip(round_tasks, round_exec_groups, strict=True):
            task_record = _task_record_from_payload(task_payload, round_id)
            best_execution = max(execution_group, key=lambda execution: float(execution.get("reward", 0.0)))
            execution_record = _execution_record_from_payload(task_payload, best_execution, round_id)
            round_task_records.append(task_record)
            round_execution_records.append(execution_record)

            for sample_index, sample_execution in enumerate(execution_group):
                sampled_record = _execution_record_from_payload(
                    task_payload,
                    sample_execution,
                    round_id,
                    solver_id=f"llm_solver_sample_{sample_index}",
                )
                all_execution_records.append(sampled_record)

            if execution_record.reward >= 1.0:
                blueprint = extract_blueprint(task_record)
                entry = {
                    "task": task_record,
                    "execution": execution_record,
                    "blueprint": blueprint,
                    "verified": True,
                    "round_id": round_id,
                }
                accepted_entries.append(entry)
                accepted_entries_by_round[round_id].append(entry)
                newly_accepted.append(entry)

            # Track all tasks with pass@k for pool construction
            passk = sum(1 for e in execution_group if float(e.get("reward", 0.0)) >= 1.0) / len(execution_group)
            blueprint = extract_blueprint(task_record)
            all_entries.append({
                "task": task_record,
                "execution": execution_record,
                "blueprint": blueprint,
                "verified": execution_record.reward >= 1.0,
                "passk": passk,
                "round_id": round_id,
            })

        if round_task_records:
            buffer.append_tasks(round_task_records)
            buffer.append_executions(round_execution_records)
            if newly_accepted:
                buffer.append_blueprints([entry["blueprint"] for entry in newly_accepted])

        all_task_records.extend(round_task_records)

        if round_id > 1:
            print("  Training Solver with GRPO...")
            print(f"    DEBUG: all_task_records={len(all_task_records)}, all_execution_records={len(all_execution_records)}")

            # Clear GPU memory before training
            import gc
            if hasattr(generator, 'model') and generator.model is not None:
                del generator.model
                generator.model = None
            if hasattr(solver, 'model') and solver.model is not None:
                del solver.model
                solver.model = None
            gc.collect()
            if torch.cuda.is_available():
                torch.cuda.empty_cache()
            print("    Cleared GPU memory before training")

            train_metrics = grpo_trainer.train(
                [task.to_dict() for task in all_task_records],
                [execution.to_dict() for execution in all_execution_records],
                checkpoint_dir,
            )

            # Models will be reloaded automatically on next use
            adapter_path = train_metrics.get("adapter_path")
            if adapter_path:
                solver.reload_adapter(adapter_path)
            print(
                    f"  GRPO: loss={train_metrics.get('loss', train_metrics.get('avg_loss', 0.0)):.3f}, "
                    f"updates={train_metrics.get('num_updates', 0)}"
                )
        else:
            train_metrics = {"loss": 0.0, "num_updates": 0}

        if round_id > warmup_rounds:
            _refresh_scorer_from_delayed_gain(
                accepted_entries_by_round=accepted_entries_by_round,
                encoder=encoder,
                scorer=scorer,
                scorer_optimizer=scorer_optimizer,
                solver_state=solver_state,
                device=device,
                current_round_id=round_id,
            )

        round_accepted = sum(1 for execution in round_execution_records if execution.reward >= 1.0)
        round_rate = round_accepted / len(round_execution_records) if round_execution_records else 0.0
        print(f"  Round {round_id}: {round_accepted}/{len(round_execution_records)} accepted ({round_rate:.1%})")
        round_metrics.append(
            {
                "round_id": round_id,
                "accepted_tasks": round_accepted,
                "total_tasks": len(round_execution_records),
                "acceptance_rate": round_rate,
                "grpo": train_metrics,
                **flow_metrics,
            }
        )

    total_tasks = len(all_task_records)
    accepted_tasks = sum(1 for execution in round_execution_records if execution.reward >= 1.0) if round_metrics else 0
    accepted_tasks = sum(metric["accepted_tasks"] for metric in round_metrics)
    acceptance_rate = accepted_tasks / total_tasks if total_tasks > 0 else 0.0

    return {
        "rounds": num_rounds,
        "total_tasks": total_tasks,
        "accepted_tasks": accepted_tasks,
        "acceptance_rate": acceptance_rate,
        "use_flow": use_flow,
        "warmup_rounds": warmup_rounds,
        "round_metrics": round_metrics,
    }


def _generate_round_tasks(
    *,
    generator: LLMGenerator,
    solver: LLMSolver,
    verifier: SimpleVerifier,
    api_simulator: Any,
    config: dict[str, Any],
    round_id: int,
    tasks_per_round: int,
    use_flow: bool,
    flow_sampler: FlowCurriculumSampler,
    solver_state: torch.Tensor,
    source_latents: torch.Tensor | None,
    flow_target_time: float,
    flow_sampling_steps: int,
    enable_repair: bool,
    enable_dedup: bool,
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    tasks = []
    execution_groups = []
    seen_prompts: set[str] = set()
    tool_menu = None
    solver_samples_per_task = int(config.get("solver_samples_per_task", 2))
    solver_sample_temperature = float(config.get("solver_sample_temperature", 0.3))
    if config.get("use_tools", False):
        from flowcurriculum_r0.tools.api_definitions import get_tool_menu

        tool_menu = get_tool_menu(config.get("domain", "restaurant"))

    for index in range(tasks_per_round):
        blueprint = None
        if use_flow:
            blueprint = flow_sampler.sample_blueprint(
                solver_state,
                source_latents,
                target_time=flow_target_time,
                num_steps=flow_sampling_steps,
            )

        task = generator.generate_task(
            domain=config.get("domain", "restaurant"),
            blueprint_hint=blueprint,
            tool_menu=tool_menu,
        )
        task["blueprint"] = blueprint
        task["task_id"] = f"{task['task_id']}-r{round_id:02d}-{index:03d}"
        if enable_dedup:
            task = _deduplicate_task(task, seen_prompts)

        group = []
        for sample_index in range(solver_samples_per_task):
            temperature_override = 0.0 if sample_index == 0 else solver_sample_temperature
            execution = solver.solve_task(
                task["prompt"],
                tools=tool_menu,
                temperature_override=temperature_override,
            )
            verification = verifier.verify_execution(task, execution, api_simulator)
            if enable_repair and not verification["accepted"]:
                execution, verification = _repair_execution(
                    solver=solver,
                    verifier=verifier,
                    task=task,
                    execution=execution,
                    verification=verification,
                    tools=tool_menu,
                    api_simulator=api_simulator,
                )
            execution["success"] = verification["accepted"]
            execution["reward"] = verification.get("reward", 1.0 if verification["accepted"] else 0.0)
            execution["error_type"] = verification.get("error_type", "none")
            execution["repaired"] = bool(execution.get("repaired", False))
            execution["sample_index"] = sample_index
            group.append(execution)
        best_execution = max(group, key=lambda execution: float(execution.get("reward", 0.0)))
        task["solver_output"] = best_execution.get("output", "")
        tasks.append(task)
        execution_groups.append(group)

    return tasks, execution_groups


def _deduplicate_task(task: dict[str, Any], seen_prompts: set[str]) -> dict[str, Any]:
    prompt = str(task.get("prompt", "")).strip()
    normalized = " ".join(prompt.lower().split())
    if normalized not in seen_prompts:
        seen_prompts.add(normalized)
        return task

    dedup_index = 2
    while normalized in seen_prompts:
        prompt = f"{task['prompt']} Variant {dedup_index}."
        normalized = " ".join(prompt.lower().split())
        dedup_index += 1
    task["prompt"] = prompt
    seen_prompts.add(normalized)
    return task


def _repair_execution(
    *,
    solver: LLMSolver,
    verifier: SimpleVerifier,
    task: dict[str, Any],
    execution: dict[str, Any],
    verification: dict[str, Any],
    tools: list[dict[str, Any]] | None,
    api_simulator: Any,
) -> tuple[dict[str, Any], dict[str, Any]]:
    repairable_errors = {"no_tool_calls", "format", "insufficient_output", "empty_output"}
    error_type = str(verification.get("error_type") or "")
    if error_type not in repairable_errors:
        return execution, verification

    repair_prompt = (
        task["prompt"]
        + "\n\nRepair instruction: output valid tool calls only, strictly using the required format."
    )
    repaired_execution = solver.solve_task(repair_prompt, tools=tools)
    repaired_verification = verifier.verify_execution(task, repaired_execution, api_simulator)
    repaired_execution["repaired"] = True
    return repaired_execution, repaired_verification


def _prepare_flow_context(
    *,
    all_entries: list[dict[str, Any]],
    solver_state: torch.Tensor,
    device: torch.device,
    encoder: BlueprintEncoder,
    flow_sampler: FlowCurriculumSampler,
    scorer: DifficultyScorer,
    flow_model: ConditionalFlowModel,
    scorer_optimizer: torch.optim.Optimizer,
    flow_optimizer: torch.optim.Optimizer,
    pool_manager: CurriculumPoolManager,
    batch_limit: int,
) -> dict[str, Any]:
    blueprints = [entry["blueprint"] for entry in all_entries]
    blueprint_dicts = [_blueprint_to_dict(blueprint) for blueprint in blueprints]
    encoded = encoder.batch_encode(blueprints)
    latents = torch.tensor(encoded, dtype=torch.float32, device=device)
    flow_sampler.set_reference_blueprints(blueprint_dicts, latents.detach())

    # Use pass@k as difficulty signal: low pass@k = frontier (hard), high pass@k = source (easy)
    # Invert so that high score = high difficulty = frontier
    passk_scores = torch.tensor(
        [1.0 - entry["passk"] for entry in all_entries], dtype=torch.float32
    )

    # Train scorer to predict difficulty from latents
    scorer.train()
    scorer_optimizer.zero_grad()
    scorer_losses = []
    for i, entry in enumerate(all_entries):
        z = latents[i].unsqueeze(0)
        pred = scorer(z, solver_state.unsqueeze(0)).squeeze()
        target = passk_scores[i].to(device)
        scorer_losses.append((pred - target) ** 2)
    if scorer_losses:
        scorer_loss_val = torch.stack(scorer_losses).mean()
        scorer_loss_val.backward()
        scorer_optimizer.step()
        scorer_loss_float = float(scorer_loss_val.detach().cpu())
    else:
        scorer_loss_float = 0.0

    source_latents, frontier_latents, _, _ = pool_manager.build_pools(
        [
            {
                "verified": entry["verified"],
                "domain": entry["blueprint"].domain,
                "call_depth": entry["blueprint"].call_depth,
            }
            for entry in all_entries
        ],
        latents.detach().cpu(),
        passk_scores,
    )

    source_latents = source_latents.to(device)
    frontier_latents = frontier_latents.to(device)
    pairs = pool_manager.ot_pairing(source_latents.detach().cpu(), frontier_latents.detach().cpu(), method="hungarian")
    flow_loss = 0.0
    if pairs:
        flow_model.train()
        selected_pairs = pairs[:batch_limit]
        flow_optimizer.zero_grad()
        losses = []
        for src_idx, fr_idx in selected_pairs:
            z_0 = source_latents[src_idx].unsqueeze(0)
            z_1 = frontier_latents[fr_idx].unsqueeze(0)
            losses.append(flow_model.compute_cfm_loss(z_0, z_1, solver_state.unsqueeze(0)))
        total_flow_loss = torch.stack(losses).mean()
        total_flow_loss.backward()
        flow_optimizer.step()
        flow_loss = float(total_flow_loss.detach().cpu())

    return {
        "source_latents": source_latents if len(source_latents) > 0 else None,
        "metrics": {
            "flow_pairs": len(pairs),
            "flow_loss": flow_loss,
            "scorer_loss": scorer_loss_float,
            "source_pool": int(source_latents.size(0)),
            "frontier_pool": int(frontier_latents.size(0)),
        },
    }


def _refresh_scorer_from_delayed_gain(
    *,
    accepted_entries_by_round: dict[int, list[dict[str, Any]]],
    encoder: BlueprintEncoder,
    scorer: DifficultyScorer,
    scorer_optimizer: torch.optim.Optimizer,
    solver_state: torch.Tensor,
    device: torch.device,
    current_round_id: int,
) -> None:
    previous_round_entries = accepted_entries_by_round.get(current_round_id - 1, [])
    current_round_entries = accepted_entries_by_round.get(current_round_id, [])
    if not previous_round_entries or not current_round_entries:
        return

    prev_success_rate = sum(entry["execution"].reward >= 1.0 for entry in previous_round_entries) / len(previous_round_entries)
    curr_success_rate = sum(entry["execution"].reward >= 1.0 for entry in current_round_entries) / len(current_round_entries)
    gain = curr_success_rate - prev_success_rate

    scorer.train()
    scorer_optimizer.zero_grad()
    losses = []
    for entry in previous_round_entries:
        latent = torch.tensor(
            encoder.encode(entry["blueprint"]),
            dtype=torch.float32,
            device=device,
        ).unsqueeze(0)
        prediction = scorer(latent, solver_state.unsqueeze(0)).squeeze()
        target = torch.tensor(gain, dtype=torch.float32, device=device)
        losses.append((prediction - target) ** 2)
    if losses:
        loss = torch.stack(losses).mean()
        loss.backward()
        scorer_optimizer.step()


def _task_record_from_payload(task: dict[str, Any], round_id: int) -> TaskRecord:
    tool_specs = [ToolSpec.from_dict(item) for item in task.get("tool_menu", [])]
    blueprint = task.get("blueprint") or {}
    gold_calls = [ToolCall(name=call["api"], arguments=call["params"]) for call in parse_tool_calls(task.get("solver_output", ""))]
    return TaskRecord(
        task_id=str(task["task_id"]),
        round_id=round_id,
        query=str(task["prompt"]),
        tool_menu=tool_specs,
        gold_calls=gold_calls,
        spec=TaskSpec(
            domain=str(task.get("domain", blueprint.get("domain", "unknown"))),
            context_type=str(blueprint.get("context_type", "synthetic")),
            source=str(task.get("source", "flowcurriculum")),
            metadata={"blueprint": blueprint},
        ),
        source=str(task.get("source", "flowcurriculum")),
    )


def _execution_record_from_payload(
    task: dict[str, Any],
    execution: dict[str, Any],
    round_id: int,
    solver_id: str = "llm_solver",
) -> TaskExecutionRecord:
    return TaskExecutionRecord(
        task_id=str(task["task_id"]),
        round_id=round_id,
        solver_id=solver_id,
        success=bool(execution.get("success", False)),
        reward=float(execution.get("reward", 0.0)),
        error_type=ErrorType(execution.get("error_type", "none") or "none"),
        steps=len(execution.get("steps", [])),
        trace=[{"output": execution.get("output", "")}],
    )


def _compute_solver_state(
    execution_records: list[TaskExecutionRecord],
    state_dim: int,
) -> torch.Tensor:
    state = torch.zeros(state_dim, dtype=torch.float32)
    if not execution_records:
        return state

    recent = execution_records[-100:]
    rewards = [record.reward for record in recent]
    steps = [record.steps for record in recent]
    state[0] = sum(reward >= 1.0 for reward in rewards) / len(rewards)
    state[1] = sum(steps) / max(1, len(steps) * 10.0)
    state[2] = len(recent) / 100.0
    error_histogram = defaultdict(int)
    for record in recent:
        error_histogram[record.error_type.value] += 1
    for index, key in enumerate(sorted(error_histogram)[: max(0, state_dim - 3)]):
        state[3 + index] = error_histogram[key] / len(recent)
    return state


def _compute_curriculum_strength(
    *,
    solver_state: torch.Tensor,
    current_round_id: int,
    total_rounds: int,
    warmup_rounds: int,
    min_strength: float,
    max_strength: float,
) -> float:
    min_strength = max(0.0, min(1.0, min_strength))
    max_strength = max(min_strength, min(1.0, max_strength))

    if total_rounds <= warmup_rounds:
        progress = 1.0
    else:
        progress = (current_round_id - warmup_rounds - 1) / max(1, total_rounds - warmup_rounds - 1)
    progress = max(0.0, min(1.0, progress))

    competence = float(solver_state[0].item()) if solver_state.numel() > 0 else 0.0
    competence = max(0.0, min(1.0, competence))

    blended = 0.5 * progress + 0.5 * competence
    return min_strength + (max_strength - min_strength) * blended


def _blueprint_to_dict(blueprint: Any) -> dict[str, Any]:
    if isinstance(blueprint, TaskBlueprint):
        return blueprint.to_dict()
    if hasattr(blueprint, "to_dict"):
        return blueprint.to_dict()
    return dict(blueprint)
