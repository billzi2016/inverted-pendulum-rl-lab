"""
Triple Inverted Pendulum on Cart (三阶倒立摆)

Physics: Lagrangian mechanics for a cart carrying three serially-linked poles.
Generalised coordinates: q = [x, θ₁, θ₂, θ₃]
Integration: 4th-order Runge-Kutta, dt=0.02 s

Observation (8D):
    [x, ẋ, sin θ₁, cos θ₁, θ̇₁, sin θ₂, cos θ₂, θ̇₂, sin θ₃, cos θ₃, θ̇₃]  → 11D
Mapped to Box for SB3 compatibility.

Action (1D continuous): force on cart F ∈ [-F_max, F_max]

Reward: -(θ₁² + θ₂² + θ₃² + 0.1·ẋ² + 0.001·F²)
Episode terminates when |x|>2.4 or any |θᵢ|>π/2, or after max_steps.
"""

from __future__ import annotations

import numpy as np
import gymnasium as gym
from gymnasium import spaces


class TripleCartPoleEnv(gym.Env):
    metadata = {"render_modes": ["rgb_array"], "render_fps": 50}

    # System parameters
    CART_MASS = 1.0
    POLE_MASS = [0.1, 0.1, 0.1]   # m₁, m₂, m₃
    POLE_LEN  = [0.5, 0.4, 0.3]   # half-length l₁, l₂, l₃
    GRAVITY   = 9.8
    FORCE_MAX = 30.0
    DT        = 0.02
    MAX_STEPS = 1000
    X_LIMIT   = 2.4
    THETA_LIMIT = np.pi / 2

    def __init__(self, render_mode: str | None = None):
        super().__init__()
        self.render_mode = render_mode
        self._step_count = 0

        obs_high = np.array([
            self.X_LIMIT * 2, np.inf,
            1.0, 1.0, np.inf,
            1.0, 1.0, np.inf,
            1.0, 1.0, np.inf,
        ], dtype=np.float32)

        self.observation_space = spaces.Box(-obs_high, obs_high, dtype=np.float32)
        self.action_space = spaces.Box(
            low=np.array([-self.FORCE_MAX], dtype=np.float32),
            high=np.array([self.FORCE_MAX], dtype=np.float32),
        )

        self._state: np.ndarray | None = None  # [x, ẋ, θ₁, θ̇₁, θ₂, θ̇₂, θ₃, θ̇₃]

    # ------------------------------------------------------------------
    # Lagrangian mass matrix and right-hand side
    # ------------------------------------------------------------------

    def _dynamics(self, state: np.ndarray, F: float) -> np.ndarray:
        """Returns dstate/dt = [ẋ, ẍ, θ̇₁, θ̈₁, θ̇₂, θ̈₂, θ̇₃, θ̈₃]."""
        M_c = self.CART_MASS
        m = self.POLE_MASS
        l = self.POLE_LEN
        g = self.GRAVITY
        n = 3

        x, xd, th1, thd1, th2, thd2, th3, thd3 = state
        th = np.array([th1, th2, th3])
        thd = np.array([thd1, thd2, thd3])

        # Total mass matrix M (4×4, generalised coords [x, θ₁, θ₂, θ₃])
        M = np.zeros((n + 1, n + 1))

        # M[0,0] = M_c + Σ mᵢ
        M[0, 0] = M_c + sum(m)

        for i in range(n):
            # Partial of cart position wrt xᵢ contribution
            # Position of pole-i tip relative to cart: sum of link projections
            # Using standard multi-link formulation
            for j in range(n):
                # Coupling between θᵢ and θⱼ
                cos_ij = np.cos(th[i] - th[j])
                # Mass contribution: every pole k ≥ max(i,j) contributes
                mk_sum = sum(m[k] for k in range(max(i, j), n))
                M[i + 1, j + 1] += mk_sum * l[i] * l[j] * cos_ij

            # Coupling cart ↔ θᵢ
            mk_sum_i = sum(m[k] for k in range(i, n))
            M[0, i + 1] = mk_sum_i * l[i] * np.cos(th[i])
            M[i + 1, 0] = M[0, i + 1]

        # Right-hand side (gravity + Coriolis)
        rhs = np.zeros(n + 1)
        rhs[0] = F

        for i in range(n):
            mk_sum_i = sum(m[k] for k in range(i, n))
            # Gravity term for θᵢ
            rhs[i + 1] = mk_sum_i * l[i] * g * np.sin(th[i])

            # Coriolis / centripetal from cart on θᵢ (zero here since cart is linear)
            for j in range(n):
                if i != j:
                    sin_ij = np.sin(th[i] - th[j])
                    mk_sum_ij = sum(m[k] for k in range(max(i, j), n))
                    rhs[i + 1] -= mk_sum_ij * l[i] * l[j] * sin_ij * thd[j] ** 2

        # Solve M * [ẍ, θ̈₁, θ̈₂, θ̈₃] = rhs
        qdd = np.linalg.solve(M, rhs)
        xdd = qdd[0]
        thdd = qdd[1:]

        return np.array([xd, xdd, thd1, thdd[0], thd2, thdd[1], thd3, thdd[2]])

    def _rk4_step(self, state: np.ndarray, F: float) -> np.ndarray:
        dt = self.DT
        k1 = self._dynamics(state, F)
        k2 = self._dynamics(state + 0.5 * dt * k1, F)
        k3 = self._dynamics(state + 0.5 * dt * k2, F)
        k4 = self._dynamics(state + dt * k3, F)
        return state + (dt / 6.0) * (k1 + 2 * k2 + 2 * k3 + k4)

    # ------------------------------------------------------------------
    # Gymnasium interface
    # ------------------------------------------------------------------

    def _get_obs(self) -> np.ndarray:
        x, xd, th1, thd1, th2, thd2, th3, thd3 = self._state
        return np.array([
            x, xd,
            np.sin(th1), np.cos(th1), thd1,
            np.sin(th2), np.cos(th2), thd2,
            np.sin(th3), np.cos(th3), thd3,
        ], dtype=np.float32)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        # Small random perturbation around upright
        self._state = self.np_random.uniform(low=-0.05, high=0.05, size=8).astype(np.float64)
        self._step_count = 0
        return self._get_obs(), {}

    def step(self, action: np.ndarray):
        F = float(np.clip(action[0], -self.FORCE_MAX, self.FORCE_MAX))
        self._state = self._rk4_step(self._state, F)
        self._step_count += 1

        x, xd, th1, thd1, th2, thd2, th3, thd3 = self._state
        th = np.array([th1, th2, th3])
        thd = np.array([thd1, thd2, thd3])

        reward = float(
            -(th[0] ** 2 + th[1] ** 2 + th[2] ** 2
              + 0.1 * xd ** 2
              + 0.001 * F ** 2)
        )

        terminated = bool(
            abs(x) > self.X_LIMIT or np.any(np.abs(th) > self.THETA_LIMIT)
        )
        truncated = self._step_count >= self.MAX_STEPS

        return self._get_obs(), reward, terminated, truncated, {}

    def render(self):
        if self.render_mode != "rgb_array":
            return None
        return self._render_frame()

    def _render_frame(self) -> np.ndarray:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        import matplotlib.patches as patches
        from io import BytesIO

        x, _, th1, _, th2, _, th3, _ = self._state
        l = self.POLE_LEN
        th = [th1, th2, th3]

        fig, ax = plt.subplots(figsize=(6, 4))
        ax.set_xlim(-3, 3)
        ax.set_ylim(-0.5, 2.5)
        ax.set_aspect("equal")
        ax.axhline(0, color="gray", lw=1)
        ax.axvline(self.X_LIMIT, color="red", lw=0.5, ls="--")
        ax.axvline(-self.X_LIMIT, color="red", lw=0.5, ls="--")

        # Cart
        cart = patches.Rectangle((x - 0.2, -0.1), 0.4, 0.2, color="#4c72b0")
        ax.add_patch(cart)

        # Poles (chain from cart top)
        cx, cy = x, 0.1
        colors = ["#c44e52", "#55a868", "#8172b3"]
        for i, (length, angle, color) in enumerate(zip(l, th, colors)):
            ex = cx + 2 * length * np.sin(angle)
            ey = cy + 2 * length * np.cos(angle)
            ax.plot([cx, ex], [cy, ey], lw=4, color=color, solid_capstyle="round")
            ax.plot(ex, ey, "o", color=color, ms=8)
            cx, cy = ex, ey

        ax.set_title(f"Triple Pendulum  θ₁={np.degrees(th1):.1f}°  θ₂={np.degrees(th2):.1f}°  θ₃={np.degrees(th3):.1f}°")
        plt.tight_layout()

        buf = BytesIO()
        fig.savefig(buf, format="png", dpi=80)
        plt.close(fig)
        buf.seek(0)

        import imageio.v2 as iio
        return iio.imread(buf)
