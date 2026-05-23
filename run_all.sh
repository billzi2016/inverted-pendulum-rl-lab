#!/usr/bin/env bash
# run_all.sh — 并行执行所有实验 notebook
# 用法：bash run_all.sh
# 日志：logs/<notebook-name>.log（每个 notebook 独立日志文件）
# 注意：07 (comparison) 依赖 01-06 的结果，需要等 01-06 完成后再运行

TIMEOUT=7200
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LOG_DIR="$SCRIPT_DIR/logs"
mkdir -p "$LOG_DIR"

# 颜色
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m'

run_nb() {
    local nb_path="$1"
    local dir="$SCRIPT_DIR/$(dirname "$nb_path")"
    local name="$(basename "$nb_path")"
    local label="$(basename "$(dirname "$nb_path")")"
    local log="$LOG_DIR/${label}.log"

    echo "[$(date '+%H:%M:%S')] ▶  START  $nb_path" | tee -a "$LOG_DIR/summary.log"
    {
        echo "=========================================="
        echo "  notebook : $nb_path"
        echo "  started  : $(date)"
        echo "=========================================="
        cd "$dir" && jupyter nbconvert \
            --to notebook \
            --execute \
            --inplace \
            --ExecutePreprocessor.timeout=$TIMEOUT \
            --ExecutePreprocessor.kernel_name=python3 \
            "$name"
        echo "=========================================="
        echo "  finished : $(date)"
        echo "=========================================="
    } > "$log" 2>&1

    if [ $? -eq 0 ]; then
        echo -e "[$(date '+%H:%M:%S')] ${GREEN}✓  DONE${NC}   $nb_path" | tee -a "$LOG_DIR/summary.log"
    else
        echo -e "[$(date '+%H:%M:%S')] ${RED}✗  FAIL${NC}   $nb_path  →  $log" | tee -a "$LOG_DIR/summary.log"
    fi
}

export -f run_nb
export TIMEOUT LOG_DIR SCRIPT_DIR

echo "日志目录：$LOG_DIR"
echo ""

# ── 阶段一：01-06 全部并行 ──────────────────────────────────────────────────
echo -e "${YELLOW}[阶段 1/3] 一阶倒立摆实验（01-06）并行启动...${NC}"
run_nb experiments/01-cartpole-random-baseline/cartpole-random-baseline.ipynb &
run_nb experiments/02-cartpole-dqn/cartpole-dqn.ipynb &
run_nb experiments/03-cartpole-ppo/cartpole-ppo.ipynb &
run_nb experiments/04-pendulum-random-baseline/pendulum-random-baseline.ipynb &
run_nb experiments/05-pendulum-ddpg/pendulum-ddpg.ipynb &
run_nb experiments/06-pendulum-sac/pendulum-sac.ipynb &
wait
echo ""

# ── 阶段二：07 对比汇总（依赖 01-06 的结果）────────────────────────────────
echo -e "${YELLOW}[阶段 2/3] 对比汇总（07）...${NC}"
run_nb experiments/07-cartpole-vs-pendulum-comparison/comparison.ipynb
echo ""

# ── 阶段三：08-11 全部并行 ──────────────────────────────────────────────────
echo -e "${YELLOW}[阶段 3/3] 二阶/三阶实验（08-11）并行启动...${NC}"
run_nb experiments/08-double-cartpole-ppo/double-cartpole-ppo.ipynb &
run_nb experiments/09-double-cartpole-sac/double-cartpole-sac.ipynb &
run_nb experiments/10-triple-cartpole-ppo/triple-cartpole-ppo.ipynb &
run_nb experiments/11-triple-cartpole-sac/triple-cartpole-sac.ipynb &
wait
echo ""

# ── 阶段四：12 高阶对比汇总（依赖 08-11 的结果）────────────────────────────
echo -e "${YELLOW}[阶段 4/4] 高阶对比汇总（12）...${NC}"
run_nb experiments/12-higher-order-comparison/comparison.ipynb
echo ""

echo "══════════════════════════════════════════════════════"
echo "  所有 notebook 执行完毕"
echo "  完整日志：$LOG_DIR/"
echo "══════════════════════════════════════════════════════"
cat "$LOG_DIR/summary.log"
