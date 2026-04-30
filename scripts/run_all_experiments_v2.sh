#!/bin/bash
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}[INFO]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

log_warn() {
    echo -e "${YELLOW}[WARN]${NC} $(date '+%Y-%m-%d %H:%M:%S') - $1"
}

run_experiment() {
    local config_file=$1
    local exp_name=$2
    local log_file="logs/${exp_name}.log"

    log_info "========================================="
    log_info "开始实验: ${exp_name}"
    log_info "配置文件: ${config_file}"
    log_info "日志文件: ${log_file}"
    log_info "========================================="

    mkdir -p logs

    if [ ! -f "${config_file}" ]; then
        echo "配置文件不存在: ${config_file}" >&2
        exit 1
    fi

    if [ -d "runs/${exp_name}" ]; then
        log_warn "结果目录已存在，保留并覆盖其中 experiment_results.json: runs/${exp_name}"
    fi

    python scripts/run_flowcurriculum_complete.py \
        --config "${config_file}" \
        > "${log_file}" 2>&1

    local result_file="runs/${exp_name}/experiment_results.json"
    log_info "Acceptance Rate: $(jq -r '.acceptance_rate' "${result_file}")"
}

main() {
    cd /root/flowcurriculum-r0
    run_experiment "configs/baseline_500_v2.json" "baseline_500_v2"
    run_experiment "configs/no_flow_500_v2.json" "no_flow_500_v2"
    run_experiment "configs/full_system_500_v2.json" "full_system_500_v2"
}

main "$@"
