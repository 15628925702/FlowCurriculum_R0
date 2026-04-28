# EXP-0052 complete loop Qwen smoke

## 目标

验证当前 complete FlowCurriculum 主循环在本地 Qwen vLLM 服务下可以真正运行，不再依赖 placeholder 路径。

## 配置

- 脚本：`scripts/run_flowcurriculum_complete.py`
- 配置：`configs/flowcurriculum_complete_test.json`
- 模型服务：本地 `Qwen2.5-VL-7B-Instruct` vLLM

## 结果

- `rounds = 5`
- `total_tasks = 100`
- `accepted_tasks = 68`
- `acceptance_rate = 0.68`

结果文件：

- `runs/flowcurriculum_complete_test/experiment_results.json`

## 结论

当前 complete-loop 主线已具备：

- warm-up rounds
- flow-guided rounds
- tool-use verifier execution
- scorer / flow 在线更新入口
- 非零 accepted task 的真实 smoke 结果

但这不是最终论文结果，仍需继续补 solver 写回闭环与全量实验。
