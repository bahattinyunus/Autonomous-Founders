"""Q-Optimize: tablo tabanlı Q-learning ile batarya destekli enerji maliyeti optimizasyonu.

Ortam, saatlik tarifeli (time-of-use) bir tesisi ve bir batarya deposunu simüle eder.
Ajan, ucuz saatlerde şarj edip pahalı saatlerde deşarj etmeyi öğrenir.
Yalnızca standart kütüphaneyi kullanır.
"""
from __future__ import annotations

import argparse
import json
import math
import random
from collections.abc import Callable, Sequence
from pathlib import Path

State = tuple[int, int]
Policy = Callable[[State], int]

IDLE, CHARGE, DISCHARGE = 0, 1, 2
ACTION_NAMES = {IDLE: "Bekle", CHARGE: "Şarj", DISCHARGE: "Deşarj"}


def tariff(hour: int) -> float:
    """Üç zamanlı tarife (birim/kWh)."""
    if hour < 6:
        return 0.08
    if hour < 17:
        return 0.15
    if hour < 22:
        return 0.28
    return 0.12


def base_demand(hour: int) -> float:
    """Gün içinde iki tepe yapan tesis yükü (kWh)."""
    return 60 + 25 * math.sin((hour - 7) * math.pi / 12) + (15 if 17 <= hour < 21 else 0)


class EnergyEnv:
    def __init__(self, capacity_steps: int = 5, step_kwh: float = 40.0, efficiency: float = 0.9,
                 noise: float = 0.1, seed: int | None = None):
        self.capacity_steps = capacity_steps
        self.step_kwh = step_kwh
        self.efficiency = efficiency
        self.noise = noise
        self.rng = random.Random(seed)
        self.hour = 0
        self.level = 0

    def reset(self) -> State:
        self.hour = 0
        self.level = 0
        return (self.hour, self.level)

    def step(self, action: int) -> tuple[State, float, bool, dict]:
        demand = base_demand(self.hour) * (1 + self.rng.uniform(-self.noise, self.noise))
        grid = demand
        if action == CHARGE and self.level < self.capacity_steps:
            self.level += 1
            grid += self.step_kwh / self.efficiency
        elif action == DISCHARGE and self.level > 0:
            self.level -= 1
            grid = max(0.0, grid - self.step_kwh)
        cost = grid * tariff(self.hour)
        self.hour += 1
        return (self.hour, self.level), -cost, self.hour >= 24, {"cost": cost, "grid_kwh": grid}


class QLearningAgent:
    def __init__(self, n_actions: int = 3, alpha: float = 0.1, gamma: float = 0.99,
                 epsilon: float = 1.0, epsilon_min: float = 0.02, epsilon_decay: float = 0.999,
                 seed: int | None = None):
        self.n_actions = n_actions
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rng = random.Random(seed)
        self.q: dict[State, list[float]] = {}

    def _values(self, state: State) -> list[float]:
        return self.q.setdefault(state, [0.0] * self.n_actions)

    def greedy(self, state: State) -> int:
        values = self._values(state)
        return values.index(max(values))

    def act(self, state: State) -> int:
        if self.rng.random() < self.epsilon:
            return self.rng.randrange(self.n_actions)
        return self.greedy(state)

    def update(self, state: State, action: int, reward: float, next_state: State, done: bool) -> None:
        target = reward if done else reward + self.gamma * max(self._values(next_state))
        values = self._values(state)
        values[action] += self.alpha * (target - values[action])

    def train(self, env: EnergyEnv, episodes: int = 5000) -> None:
        for _ in range(episodes):
            state, done = env.reset(), False
            while not done:
                action = self.act(state)
                next_state, reward, done, _ = env.step(action)
                self.update(state, action, reward, next_state, done)
                state = next_state
            self.epsilon = max(self.epsilon_min, self.epsilon * self.epsilon_decay)

    def save(self, path: str | Path) -> None:
        table = {f"{h},{lvl}": v for (h, lvl), v in sorted(self.q.items())}
        Path(path).write_text(json.dumps(table, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> None:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self.q = {tuple(int(p) for p in k.split(",")): v for k, v in raw.items()}


def idle_policy(state: State) -> int:
    return IDLE


def evaluate(policy: Policy, episodes: int = 200, seed: int = 0, **env_kwargs) -> float:
    """Politikanın günlük ortalama maliyeti. Aynı seed, aynı talep senaryolarını üretir."""
    env = EnergyEnv(seed=seed, **env_kwargs)
    total = 0.0
    for _ in range(episodes):
        state, done = env.reset(), False
        while not done:
            state, _, done, info = env.step(policy(state))
            total += info["cost"]
    return total / episodes


def daily_schedule(agent: QLearningAgent, **env_kwargs) -> list[tuple[int, int, int]]:
    """Gürültüsüz bir günde açgözlü politikanın (saat, aksiyon, batarya seviyesi) planı."""
    env = EnergyEnv(noise=0.0, **env_kwargs)
    state, done, plan = env.reset(), False, []
    while not done:
        action = agent.greedy(state)
        hour = state[0]
        state, _, done, _ = env.step(action)
        plan.append((hour, action, state[1]))
    return plan


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Q-Optimize enerji optimizasyonu")
    parser.add_argument("--episodes", type=int, default=5000, help="Eğitim bölümü (gün) sayısı")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save", help="Öğrenilen Q-tablosunu JSON olarak kaydet")
    args = parser.parse_args(argv)

    agent = QLearningAgent(seed=args.seed)
    agent.train(EnergyEnv(seed=args.seed), args.episodes)
    baseline = evaluate(idle_policy, seed=args.seed + 1)
    optimized = evaluate(agent.greedy, seed=args.seed + 1)

    print(f"Eğitim: {args.episodes} gün")
    print(f"Batarya kullanılmadan günlük maliyet : {baseline:8.2f}")
    print(f"Q-learning politikasıyla maliyet     : {optimized:8.2f}")
    print(f"Tasarruf                             : %{100 * (baseline - optimized) / baseline:.1f}")
    print("\nSaat  Tarife  Aksiyon  Batarya")
    for hour, action, level in daily_schedule(agent):
        print(f"{hour:02d}:00  {tariff(hour):.2f}   {ACTION_NAMES[action]:7}  {'#' * level}")
    if args.save:
        agent.save(args.save)
        print(f"\nQ-tablosu kaydedildi: {args.save}")


if __name__ == "__main__":
    main()
