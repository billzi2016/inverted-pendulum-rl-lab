#!/usr/bin/env bash
# run_all.sh — 按顺序执行所有实验 notebook
# 用法：bash run_all.sh
# 注意：07 (comparison) 依赖 01-06 的结果，08-11 独立运行

set -e
TIMEOUT=7200   # 单个 notebook 最长 2 小时

execute() {
    local nb="$1"
    local dir=$(dirname "$nb")
    local name=$(basename "$nb")
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ▶  $nb"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    (
        cd "$dir"
        jupyter nbconvert \
            --to notebook \
            --execute \
            --inplace \
            --ExecutePreprocessor.timeout=$TIMEOUT \
            --ExecutePreprocessor.kernel_name=python3 \
            "$name"
    )
    echo "  ✓  Done: $nb"
}

cd "$(dirname "$0")"

execute experiments/01-cartpole-random-baseline/cartpole-random-baseline.ipynb
execute experiments/02-cartpole-dqn/cartpole-dqn.ipynb
execute experiments/03-cartpole-ppo/cartpole-ppo.ipynb
execute experiments/04-pendulum-random-baseline/pendulum-random-baseline.ipynb
execute experiments/05-pendulum-ddpg/pendulum-ddpg.ipynb
execute experiments/06-pendulum-sac/pendulum-sac.ipynb
execute experiments/07-cartpole-vs-pendulum-comparison/comparison.ipynb

# 二阶/三阶可以并行，但串行更省内存
execute experiments/08-double-cartpole-ppo/double-cartpole-ppo.ipynb
execute experiments/09-double-cartpole-sac/double-cartpole-sac.ipynb
execute experiments/10-triple-cartpole-ppo/triple-cartpole-ppo.ipynb
execute experiments/11-triple-cartpole-sac/triple-cartpole-sac.ipynb

echo ""
echo "══════════════════════════════════════════════════════"
echo "  所有 notebook 执行完毕"
echo "══════════════════════════════════════════════════════"
