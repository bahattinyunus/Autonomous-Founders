"""Q-Optimize: tablo tabanlı Q-learning ile veri merkezi sunucu uyku planlaması.

Ortam, saatlik tarifeli bir sunucu kümesini simüle eder. Ajan, yük düşükken
sunucuları uyku moduna alıp yük artmadan önce uyandırmayı öğrenir; karşılanamayan
yük (SLA ihlali) cezalandırılır. Yalnızca standart kütüphaneyi kullanır.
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

HOLD, SLEEP, WAKE = 0, 1, 2
ACTION_NAMES = {HOLD: "Sabit", SLEEP: "Uyut", WAKE: "Uyandır"}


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
    """Gece düşük, öğleden sonra tepe yapan iş yükü (istek birimi/saat)."""
    return 400 + 250 * math.sin((hour - 9) * math.pi / 12)


class EnergyEnv:
    """Durum: (saat, aktif sunucu sayısı). Aksiyon: sabit tut / bir sunucuyu uyut / bir sunucuyu uyandır."""

    def __init__(self, n_servers: int = 8, capacity: float = 100.0, idle_kwh: float = 2.0,
                 dynamic_kwh: float = 3.0, sleep_kwh: float = 0.2, wake_kwh: float = 0.5,
                 unserved_penalty: float = 0.05, noise: float = 0.1, seed: int | None = None):
        self.n_servers = n_servers
        self.capacity = capacity
        self.idle_kwh = idle_kwh
        self.dynamic_kwh = dynamic_kwh
        self.sleep_kwh = sleep_kwh
        self.wake_kwh = wake_kwh
        self.unserved_penalty = unserved_penalty
        self.noise = noise
        self.rng = random.Random(seed)
        self.hour = 0
        self.active = n_servers

    def reset(self) -> State:
        self.hour = 0
        self.active = self.n_servers
        return (self.hour, self.active)

    def step(self, action: int) -> tuple[State, float, bool, dict]:
        energy = 0.0
        if action == SLEEP and self.active > 1:
            self.active -= 1
        elif action == WAKE and self.active < self.n_servers:
            self.active += 1
            energy += self.wake_kwh
        demand = base_demand(self.hour) * (1 + self.rng.uniform(-self.noise, self.noise))
        served = min(demand, self.active * self.capacity)
        unserved = demand - served
        energy += (self.active * self.idle_kwh + self.dynamic_kwh * served / self.capacity
                   + (self.n_servers - self.active) * self.sleep_kwh)
        cost = energy * tariff(self.hour)
        reward = -(cost + self.unserved_penalty * unserved)
        self.hour += 1
        info = {"cost": cost, "energy_kwh": energy, "demand": demand, "unserved": unserved}
        return (self.hour, self.active), reward, self.hour >= 24, info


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
        table = {f"{h},{n}": v for (h, n), v in sorted(self.q.items())}
        Path(path).write_text(json.dumps(table, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> None:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self.q = {tuple(int(p) for p in k.split(",")): v for k, v in raw.items()}


def always_on_policy(state: State) -> int:
    return HOLD


def evaluate(policy: Policy, episodes: int = 200, seed: int = 0, **env_kwargs) -> dict[str, float]:
    """Politikanın günlük ortalamaları. Aynı seed, aynı talep senaryolarını üretir."""
    env = EnergyEnv(seed=seed, **env_kwargs)
    cost = energy = demand = unserved = 0.0
    for _ in range(episodes):
        state, done = env.reset(), False
        while not done:
            state, _, done, info = env.step(policy(state))
            cost += info["cost"]
            energy += info["energy_kwh"]
            demand += info["demand"]
            unserved += info["unserved"]
    return {"cost": cost / episodes, "energy_kwh": energy / episodes, "unserved_pct": 100 * unserved / demand}


def daily_schedule(agent: QLearningAgent, **env_kwargs) -> list[tuple[int, int, int]]:
    """Gürültüsüz bir günde açgözlü politikanın (saat, aksiyon, aktif sunucu) planı."""
    env = EnergyEnv(noise=0.0, **env_kwargs)
    state, done, plan = env.reset(), False, []
    while not done:
        action = agent.greedy(state)
        hour = state[0]
        state, _, done, _ = env.step(action)
        plan.append((hour, action, state[1]))
    return plan


def main(argv: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Q-Optimize sunucu uyku planlaması")
    parser.add_argument("--episodes", type=int, default=5000, help="Eğitim bölümü (gün) sayısı")
    parser.add_argument("--servers", type=int, default=8, help="Kümedeki sunucu sayısı")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--save", help="Öğrenilen Q-tablosunu JSON olarak kaydet")
    args = parser.parse_args(argv)

    agent = QLearningAgent(seed=args.seed)
    agent.train(EnergyEnv(n_servers=args.servers, seed=args.seed), args.episodes)
    baseline = evaluate(always_on_policy, seed=args.seed + 1, n_servers=args.servers)
    optimized = evaluate(agent.greedy, seed=args.seed + 1, n_servers=args.servers)

    print(f"Eğitim: {args.episodes} gün, {args.servers} sunucu\n")
    print(f"{'':24}{'Maliyet':>9}{'Enerji kWh':>12}{'Karşılanamayan yük':>21}")
    for name, r in (("Tüm sunucular açık", baseline), ("Q-learning politikası", optimized)):
        print(f"{name:24}{r['cost']:9.2f}{r['energy_kwh']:12.1f}{r['unserved_pct']:20.2f}%")
    print(f"\nMaliyet tasarrufu: %{100 * (baseline['cost'] - optimized['cost']) / baseline['cost']:.1f}")
    print("\nSaat   Tarife  Yük  Aksiyon  Aktif / Uykuda")
    for hour, action, active in daily_schedule(agent, n_servers=args.servers):
        bar = "#" * active + "." * (args.servers - active)
        print(f"{hour:02d}:00  {tariff(hour):.2f}   {base_demand(hour):4.0f} {ACTION_NAMES[action]:8} {bar}")
    if args.save:
        agent.save(args.save)
        print(f"\nQ-tablosu kaydedildi: {args.save}")


if __name__ == "__main__":
    main()
