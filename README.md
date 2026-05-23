# Inverted Pendulum RL Lab

专注于倒立摆问题的强化学习实验室，覆盖离散控制与连续控制两类经典环境。

## 环境介绍

### CartPole-v1（离散动作）
小车上的倒立摆。目标：通过左右推动小车，使杆子保持竖立。
- 状态空间：4维（小车位置、速度、杆角度、杆角速度）
- 动作空间：离散 2（向左推 / 向右推）
- 奖励：每存活一步 +1
- 成功条件：连续 100 episode 平均分 ≥ 475

### Pendulum-v1（连续动作）
自由悬挂的单摆。目标：施加力矩将摆甩起并保持在顶部。
- 状态空间：3维（cos θ, sin θ, 角速度）
- 动作空间：连续 \[-2, 2\]（力矩）
- 奖励：基于角度偏差、角速度和控制量的负值，越接近 0 越好

## 实验列表

| # | 实验 | 环境 | 算法 | 控制类型 |
|---|------|------|------|---------|
| 01 | Random Baseline | CartPole-v1 | Random | 离散 |
| 02 | DQN | CartPole-v1 | Deep Q-Network | 离散 |
| 03 | PPO | CartPole-v1 | Proximal Policy Optimization | 离散 |
| 04 | Random Baseline | Pendulum-v1 | Random | 连续 |
| 05 | DDPG | Pendulum-v1 | Deep Deterministic Policy Gradient | 连续 |
| 06 | SAC | Pendulum-v1 | Soft Actor-Critic | 连续 |
| 07 | 算法对比 | 两种环境 | 综合对比 | — |

## 快速开始

```bash
# 创建虚拟环境
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate

# 安装依赖
pip install -e .

# 启动 JupyterLab
jupyter lab
```

## 学习路径

```
倒立摆入门
├── 01 → 随机策略基线（理解环境）
├── 02 → DQN（值函数方法，离散控制）
├── 03 → PPO（策略梯度方法，离散控制）
├── 04 → 连续环境基线
├── 05 → DDPG（确定性策略，连续控制）
├── 06 → SAC（最大熵框架，连续控制）
└── 07 → 汇总对比，理解各算法适用场景
```
