#!/bin/bash
# FlowCurriculum-R0 完整实验串行执行脚本
# 依次运行三组对比实验：baseline、no_flow、full_system
# 每组实验：10 轮 × 50 任务 = 500 任务

set -e  # 遇到错误立即退出
set -u  # 使用未定义变量时退出

# 颜色输出
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# 日志函数
log_info() {
    echo -e "${GREEN}[INFO]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

# 检查 GPU 显存
check_gpu() {
    log_info "检查 GPU 状态..."
    nvidia-smi --query-gpu=memory.used,memory.total --format=csv,noheader
}

# 运行单个实验
run_experiment() {
    local config_file=$1
    local exp_name=$2
    local log_file="logs/${exp_name}.log"

    log_info "========================================="
    log_info "开始实验: ${exp_name}"
    log_info "配置文件: ${config_file}"
    log_info "日志文件: ${log_file}"
    log_info "========================================="

    # 检查配置文件是否存在
    if [ ! -f "${config_file}" ]; then
        log_error "配置文件不存在: ${config_file}"
        exit 1
    fi

    # 清理旧结果
    local run_dir="runs/${exp_name}"
    if [ -d "${run_dir}" ]; then
        log_warn "删除旧结果目录: ${run_dir}"
        rm -rf "${run_dir}"
    fi

    # 记录开始时间
    local start_time=$(date +%s)
    log_info "实验开始时间: $(date '+%Y-%m-%d %H:%M:%S')"

    # 运行实验
    python scripts/run_flowcurriculum_complete.py \
        --config "${config_file}" \
        > "${log_file}" 2>&1

    local exit_code=$?

    # 记录结束时间
    local end_time=$(date +%s)
    local duration=$((end_time - start_time))
    local hours=$((duration / 3600))
    local minutes=$(((duration % 3600) / 60))
    local seconds=$((duration % 60))

    log_info "实验结束时间: $(date '+%Y-%m-%d %H:%M:%S')"
    log_info "实验耗时: ${hours}h ${minutes}m ${seconds}s"

    # 检查实验是否成功
    if [ ${exit_code} -ne 0 ]; then
        log_error "实验失败: ${exp_name} (退出码: ${exit_code})"
        log_error "查看日志: tail -100 ${log_file}"
        exit ${exit_code}
    fi

    # 检查结果文件
    local result_file="${run_dir}/experiment_results.json"
    if [ ! -f "${result_file}" ]; then
        log_error "结果文件不存在: ${result_file}"
        exit 1
    fi

    # 显示关键指标
    log_info "实验结果:"
    log_info "  - Acceptance Rate: $(jq -r '.acceptance_rate' ${result_file})"
    log_info "  - Total Tasks: $(jq -r '.total_tasks' ${result_file})"
    log_info "  - Accepted Tasks: $(jq -r '.accepted_tasks' ${result_file})"

    # 显示每轮指标
    log_info "  - Round Metrics:"
    jq -r '.round_metrics[] | "    Round \(.round_id): \(.acceptance_rate * 100 | round)% (\(.accepted_tasks)/\(.total_tasks)), GRPO loss=\(.grpo.loss // 0 | . * 1000 | round / 1000), updates=\(.grpo.num_updates // 0)"' ${result_file}

    log_info "实验完成: ${exp_name}"
    log_info ""

    # 清理 GPU 显存
    log_info "清理 GPU 显存..."
    python -c "import torch; torch.cuda.empty_cache()" 2>/dev/null || true
    sleep 10
}

# 主函数
main() {
    log_info "========================================="
    log_info "FlowCurriculum-R0 完整实验开始"
    log_info "========================================="

    # 切换到项目目录
    cd /root/flowcurriculum-r0

    # 创建日志目录
    mkdir -p logs

    # 检查 GPU
    check_gpu

    # 记录总开始时间
    local total_start_time=$(date +%s)

    # 实验 1: baseline_500
    run_experiment "configs/baseline_500.json" "baseline_500"

    # 实验 2: no_flow_500
    run_experiment "configs/no_flow_500.json" "no_flow_500"

    # 实验 3: full_system_500
    run_experiment "configs/full_system_500.json" "full_system_500"

    # 记录总结束时间
    local total_end_time=$(date +%s)
    local total_duration=$((total_end_time - total_start_time))
    local total_hours=$((total_duration / 3600))
    local total_minutes=$(((total_duration % 3600) / 60))
    local total_seconds=$((total_duration % 60))

    log_info "========================================="
    log_info "所有实验完成！"
    log_info "总耗时: ${total_hours}h ${total_minutes}m ${total_seconds}s"
    log_info "========================================="

    # 生成对比报告
    log_info "生成对比报告..."
    cat > runs/comparison_summary.txt << EOF
FlowCurriculum-R0 实验对比报告
生成时间: $(date '+%Y-%m-%d %H:%M:%S')
总耗时: ${total_hours}h ${total_minutes}m ${total_seconds}s

========================================
实验 1: Baseline (无 flow, 无 curriculum)
========================================
$(jq -r '"Acceptance Rate: \(.acceptance_rate * 100 | round)%\nTotal Tasks: \(.total_tasks)\nAccepted Tasks: \(.accepted_tasks)"' runs/baseline_500/experiment_results.json)

Round Metrics:
$(jq -r '.round_metrics[] | "  Round \(.round_id): \(.acceptance_rate * 100 | round)% (\(.accepted_tasks)/\(.total_tasks))"' runs/baseline_500/experiment_results.json)

========================================
实验 2: No Flow (有 curriculum, 无 flow)
========================================
$(jq -r '"Acceptance Rate: \(.acceptance_rate * 100 | round)%\nTotal Tasks: \(.total_tasks)\nAccepted Tasks: \(.accepted_tasks)"' runs/no_flow_500/experiment_results.json)

Round Metrics:
$(jq -r '.round_metrics[] | "  Round \(.round_id): \(.acceptance_rate * 100 | round)% (\(.accepted_tasks)/\(.total_tasks))"' runs/no_flow_500/experiment_results.json)

========================================
实验 3: Full System (完整 FlowCurriculum)
========================================
$(jq -r '"Acceptance Rate: \(.acceptance_rate * 100 | round)%\nTotal Tasks: \(.total_tasks)\nAccepted Tasks: \(.accepted_tasks)"' runs/full_system_500/experiment_results.json)

Round Metrics:
$(jq -r '.round_metrics[] | "  Round \(.round_id): \(.acceptance_rate * 100 | round)% (\(.accepted_tasks)/\(.total_tasks))"' runs/full_system_500/experiment_results.json)

========================================
对比总结
========================================
Baseline:     $(jq -r '.acceptance_rate * 100 | round' runs/baseline_500/experiment_results.json)%
No Flow:      $(jq -r '.acceptance_rate * 100 | round' runs/no_flow_500/experiment_results.json)%
Full System:  $(jq -r '.acceptance_rate * 100 | round' runs/full_system_500/experiment_results.json)%

EOF

    log_info "对比报告已保存到: runs/comparison_summary.txt"
    cat runs/comparison_summary.txt

    log_info ""
    log_info "========================================="
    log_info "实验完成！下一步："
    log_info "1. 查看详细日志: logs/*.log"
    log_info "2. 查看实验结果: runs/*/experiment_results.json"
    log_info "3. 查看对比报告: runs/comparison_summary.txt"
    log_info "========================================="
}

# 捕获 Ctrl+C
trap 'log_error "实验被中断"; exit 130' INT

# 运行主函数
main "$@"
