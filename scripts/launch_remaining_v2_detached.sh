#!/usr/bin/env bash
set -euo pipefail

ROOT="/root/flowcurriculum-r0"
SESSION_NAME="${1:-flow500_v2_remaining}"
LOG_FILE="$ROOT/logs/${SESSION_NAME}.launcher.log"
RUN_CMD="cd $ROOT && bash scripts/run_remaining_experiments_v2.sh"

mkdir -p "$ROOT/logs"

if command -v tmux >/dev/null 2>&1; then
    if tmux has-session -t "$SESSION_NAME" 2>/dev/null; then
        echo "tmux session already exists: $SESSION_NAME"
        echo "Attach with: tmux attach -t $SESSION_NAME"
        exit 1
    fi

    tmux new-session -d -s "$SESSION_NAME" "$RUN_CMD >> \"$LOG_FILE\" 2>&1"
    echo "Started in tmux session: $SESSION_NAME"
    echo "Launcher log: $LOG_FILE"
    echo "Attach: tmux attach -t $SESSION_NAME"
    echo "Monitor: tail -f $LOG_FILE"
    exit 0
fi

PID_FILE="$ROOT/logs/${SESSION_NAME}.pid"
if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
    echo "background process already running: PID $(cat "$PID_FILE")"
    echo "Monitor: tail -f $LOG_FILE"
    exit 1
fi

setsid nohup bash -lc "$RUN_CMD" >> "$LOG_FILE" 2>&1 < /dev/null &
echo $! > "$PID_FILE"
echo "Started with nohup/setsid: PID $(cat "$PID_FILE")"
echo "Launcher log: $LOG_FILE"
echo "Monitor: tail -f $LOG_FILE"
