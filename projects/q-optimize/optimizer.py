"""Q-Optimize: tablo tabanlı Q-learning ve Double Q-learning ile sunucu uyku planlaması.

Ortam, saatlik tarifeli bir sunucu kümesini simüle eder. Opsiyonel 24 saatlik CSV
telemetri profili ve dış ortam sıcaklığına bağlı PUE soğutma çarpanını destekler.
Ajan, yük düşükken sunucuları uyku moduna alıp yük artmadan önce uyandırmayı öğrenir;
karşılanamayan yük (SLA ihlali) cezalandırılır. Yalnızca standart kütüphaneyi kullanır.
"""
from __future__ import annotations

import argparse
import csv
import json
import math
import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from pathlib import Path

State = tuple[int, int]
Policy = Callable[[State], int]

HOLD, SLEEP, WAKE = 0, 1, 2
ACTION_NAMES = {HOLD: "Sabit", SLEEP: "Uyut", WAKE: "Uyandır"}


@dataclass(frozen=True)
class TelemetryRow:
    """24 saatlik veri merkezi telemetri kaydı."""

    hour: int
    demand: float
    tariff: float
    ambient_c: float = 22.0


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


def _pue_multiplier(ambient_c: float) -> float:
    """Ortam sıcaklığı 22°C üstündeyken soğutma yükü (PUE) çarpanı."""
    return 1.0 + max(0.0, ambient_c - 22.0) * 0.015


def _normalize_telemetry(telemetry: Sequence[TelemetryRow]) -> tuple[TelemetryRow, ...]:
    if len(telemetry) != 24:
        raise ValueError(f"Telemetri tam 24 saat içermelidir, alınan: {len(telemetry)}")
    ordered = tuple(sorted(telemetry, key=lambda r: r.hour))
    if [r.hour for r in ordered] != list(range(24)):
        raise ValueError("Telemetri saatleri 0..23 aralığını eksiksiz ve tekrarsız kapsamalıdır.")
    for row in ordered:
        if row.demand < 0 or row.tariff < 0:
            raise ValueError(f"Saat {row.hour} için demand ve tariff negatif olamaz.")
    return ordered


def load_telemetry_csv(path: str | Path) -> list[TelemetryRow]:
    """24 saatlik veri merkezi telemetri CSV dosyasını yükler ve doğrular."""
    with Path(path).open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV başlık satırı bulunamadı.")
        required = {"hour", "demand", "tariff"}
        missing = required - set(reader.fieldnames)
        if missing:
            missing_cols = ", ".join(sorted(missing))
            raise ValueError(f"CSV içinde zorunlu sütunlar eksik: {missing_cols}")
        rows: list[TelemetryRow] = []
        for raw in reader:
            ambient_raw = raw.get("ambient_c")
            ambient_c = float(ambient_raw) if ambient_raw not in (None, "") else 22.0
            demand = float(raw["demand"])
            unit_tariff = float(raw["tariff"])
            if not (math.isfinite(demand) and math.isfinite(unit_tariff) and math.isfinite(ambient_c)):
                raise ValueError("CSV içinde geçersiz (NaN/Sonsuz) sayısal değer bulundu.")
            rows.append(
                TelemetryRow(
                    hour=int(raw["hour"]),
                    demand=demand,
                    tariff=unit_tariff,
                    ambient_c=ambient_c,
                )
            )
    return list(_normalize_telemetry(rows))


def _parse_state_key(key: str) -> State:
    hour_str, active_str = key.split(",")
    return (int(hour_str), int(active_str))


class EnergyEnv:
    """Durum: (saat, aktif sunucu sayısı). Aksiyon: sabit tut / bir sunucuyu uyut / bir sunucuyu uyandır."""

    def __init__(
        self,
        n_servers: int = 8,
        capacity: float = 100.0,
        idle_kwh: float = 2.0,
        dynamic_kwh: float = 3.0,
        sleep_kwh: float = 0.2,
        wake_kwh: float = 0.5,
        unserved_penalty: float = 0.05,
        noise: float = 0.1,
        seed: int | None = None,
        telemetry: Sequence[TelemetryRow] | None = None,
    ):
        if n_servers < 1:
            raise ValueError(f"n_servers en az 1 olmalı, alınan: {n_servers}")
        if capacity <= 0 or not math.isfinite(capacity):
            raise ValueError(f"capacity pozitif olmalı, alınan: {capacity}")
        self.n_servers = n_servers
        self.capacity = capacity
        self.idle_kwh = idle_kwh
        self.dynamic_kwh = dynamic_kwh
        self.sleep_kwh = sleep_kwh
        self.wake_kwh = wake_kwh
        self.unserved_penalty = unserved_penalty
        self.noise = noise
        self.telemetry: tuple[TelemetryRow, ...] | None = (
            _normalize_telemetry(telemetry) if telemetry is not None else None
        )
        self.rng = random.Random(seed)
        self.hour = 0
        self.active = n_servers

    def reset(self) -> State:
        self.hour = 0
        self.active = self.n_servers
        return (self.hour, self.active)

    def step(self, action: int) -> tuple[State, float, bool, dict[str, float]]:
        if self.hour >= 24:
            raise RuntimeError("Bölüm tamamlandı (hour >= 24); reset() çağırın.")
        if action not in (HOLD, SLEEP, WAKE):
            raise ValueError(f"Geçersiz aksiyon: {action}")
        energy = 0.0
        if action == SLEEP and self.active > 1:
            self.active -= 1
        elif action == WAKE and self.active < self.n_servers:
            self.active += 1
            energy += self.wake_kwh

        noise_factor = 1 + self.rng.uniform(-self.noise, self.noise)
        if self.telemetry is None:
            demand = base_demand(self.hour) * noise_factor
            unit_tariff = tariff(self.hour)
            pue = 1.0
        else:
            row = self.telemetry[self.hour]
            demand = row.demand * noise_factor
            unit_tariff = row.tariff
            pue = _pue_multiplier(row.ambient_c)

        served = min(demand, self.active * self.capacity)
        unserved = demand - served
        energy += (
            self.active * self.idle_kwh
            + self.dynamic_kwh * served / self.capacity
            + (self.n_servers - self.active) * self.sleep_kwh
        )
        if self.telemetry is not None:
            energy *= pue
        cost = energy * unit_tariff
        reward = -(cost + self.unserved_penalty * unserved)
        self.hour += 1
        info = {
            "cost": cost,
            "energy_kwh": energy,
            "demand": demand,
            "unserved": unserved,
            "pue": pue,
        }
        return (self.hour, self.active), reward, self.hour >= 24, info


class QLearningAgent:
    def __init__(
        self,
        n_actions: int = 3,
        alpha: float = 0.1,
        gamma: float = 0.99,
        epsilon: float = 1.0,
        epsilon_min: float = 0.02,
        epsilon_decay: float = 0.999,
        seed: int | None = None,
    ):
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
        values = self.q.get(state, [0.0] * self.n_actions)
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
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(table, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> None:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self.q = {_parse_state_key(k): [float(x) for x in v] for k, v in raw.items()}


class DoubleQLearningAgent:
    """İki bağımsız Q tablosu (q_a, q_b) ile aşırı tahmin yanlılığını azaltan Double Q-Learning ajanı."""

    def __init__(
        self,
        n_actions: int = 3,
        alpha: float = 0.1,
        gamma: float = 0.99,
        epsilon: float = 1.0,
        epsilon_min: float = 0.02,
        epsilon_decay: float = 0.999,
        seed: int | None = None,
    ):
        self.n_actions = n_actions
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.epsilon_min = epsilon_min
        self.epsilon_decay = epsilon_decay
        self.rng = random.Random(seed)
        self.q_a: dict[State, list[float]] = {}
        self.q_b: dict[State, list[float]] = {}

    def _values_a(self, state: State) -> list[float]:
        return self.q_a.setdefault(state, [0.0] * self.n_actions)

    def _values_b(self, state: State) -> list[float]:
        return self.q_b.setdefault(state, [0.0] * self.n_actions)

    def greedy(self, state: State) -> int:
        va = self.q_a.get(state, [0.0] * self.n_actions)
        vb = self.q_b.get(state, [0.0] * self.n_actions)
        combined = [a + b for a, b in zip(va, vb, strict=True)]
        return combined.index(max(combined))

    def act(self, state: State) -> int:
        if self.rng.random() < self.epsilon:
            return self.rng.randrange(self.n_actions)
        return self.greedy(state)

    def update(
        self,
        state: State,
        action: int,
        reward: float,
        next_state: State,
        done: bool,
        *,
        update_a: bool | None = None,
    ) -> None:
        choose_a = (self.rng.random() < 0.5) if update_a is None else update_a
        if choose_a:
            va = self._values_a(state)
            if done:
                target = reward
            else:
                next_a = self._values_a(next_state)
                best_next = next_a.index(max(next_a))
                target = reward + self.gamma * self._values_b(next_state)[best_next]
            va[action] += self.alpha * (target - va[action])
        else:
            vb = self._values_b(state)
            if done:
                target = reward
            else:
                next_b = self._values_b(next_state)
                best_next = next_b.index(max(next_b))
                target = reward + self.gamma * self._values_a(next_state)[best_next]
            vb[action] += self.alpha * (target - vb[action])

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
        payload = {
            "q_a": {f"{h},{n}": v for (h, n), v in sorted(self.q_a.items())},
            "q_b": {f"{h},{n}": v for (h, n), v in sorted(self.q_b.items())},
        }
        out = Path(path)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def load(self, path: str | Path) -> None:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
        self.q_a = {_parse_state_key(k): [float(x) for x in v] for k, v in raw["q_a"].items()}
        self.q_b = {_parse_state_key(k): [float(x) for x in v] for k, v in raw["q_b"].items()}


def always_on_policy(state: State) -> int:
    return HOLD


def reactive_threshold_policy(
    capacity: float = 100.0,
    n_servers: int = 8,
    telemetry: Sequence[TelemetryRow] | None = None,
) -> Policy:
    """O saatin beklenen talebine göre eşik kuralıyla uyut/uyandır yapan sezgisel politika."""
    profile = _normalize_telemetry(telemetry) if telemetry is not None else None

    def _policy(state: State) -> int:
        hour, active = state
        clamped_hour = min(max(hour, 0), 23)
        expected = profile[clamped_hour].demand if profile is not None else base_demand(clamped_hour)
        needed = min(n_servers, max(1, math.ceil(expected * 1.1 / capacity)))
        if active < needed:
            return WAKE
        if active > needed:
            return SLEEP
        return HOLD

    return _policy


def evaluate(policy: Policy, episodes: int = 200, seed: int = 0, **env_kwargs) -> dict[str, float]:
    """Politikanın günlük ortalamaları. Aynı seed, aynı talep senaryolarını üretir."""
    if episodes < 1:
        raise ValueError(f"episodes en az 1 olmalı, alınan: {episodes}")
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
    return {
        "cost": cost / episodes,
        "energy_kwh": energy / episodes,
        "unserved_pct": (100 * unserved / demand) if demand > 0 else 0.0,
    }


def benchmark_policies(
    episodes: int = 200,
    train_episodes: int = 5000,
    seed: int = 42,
    **env_kwargs,
) -> dict[str, dict[str, float]]:
    """always_on, reactive, q_learning ve double_q politikalarını aynı tohumla karşılaştırır."""
    n_servers = int(env_kwargs.get("n_servers", 8))
    capacity = float(env_kwargs.get("capacity", 100.0))
    telemetry = env_kwargs.get("telemetry")

    q_agent = QLearningAgent(seed=seed)
    q_agent.train(EnergyEnv(seed=seed, **env_kwargs), episodes=train_episodes)

    dq_agent = DoubleQLearningAgent(seed=seed)
    dq_agent.train(EnergyEnv(seed=seed, **env_kwargs), episodes=train_episodes)

    reactive = reactive_threshold_policy(capacity=capacity, n_servers=n_servers, telemetry=telemetry)
    eval_seed = seed + 1
    policies: dict[str, Policy] = {
        "always_on": always_on_policy,
        "reactive": reactive,
        "q_learning": q_agent.greedy,
        "double_q": dq_agent.greedy,
    }
    results = {
        name: evaluate(policy, episodes=episodes, seed=eval_seed, **env_kwargs)
        for name, policy in policies.items()
    }
    baseline_cost = results["always_on"]["cost"]
    for metrics in results.values():
        metrics["savings_pct"] = (
            100.0 * (baseline_cost - metrics["cost"]) / baseline_cost if baseline_cost > 0 else 0.0
        )
    return results


def daily_schedule(
    agent: QLearningAgent | DoubleQLearningAgent,
    **env_kwargs,
) -> list[tuple[int, int, int]]:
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
    import sys

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")
    if hasattr(sys.stderr, "reconfigure"):
        sys.stderr.reconfigure(errors="replace")

    parser = argparse.ArgumentParser(description="Q-Optimize sunucu uyku planlaması")
    parser.add_argument("--episodes", type=int, default=5000, help="Eğitim bölümü (gün) sayısı")
    parser.add_argument("--servers", type=int, default=8, help="Kümedeki sunucu sayısı")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--telemetry", help="24 saatlik CSV telemetri dosya yolu")
    parser.add_argument(
        "--algo",
        choices=("q", "double-q"),
        default="q",
        help="Öğrenme algoritması (varsayılan: q)",
    )
    parser.add_argument(
        "--benchmark",
        action="store_true",
        help="always_on, reactive, q_learning ve double_q politikalarını karşılaştır",
    )
    parser.add_argument("--save", help="Öğrenilen Q-tablosunu JSON olarak kaydet")
    parser.add_argument("--export-plan", help="24 saatlik uyku planı ve karbon tasarrufunu JSON olarak kaydet")
    parser.add_argument("--co2-kg-per-kwh", type=float, default=0.42, help="kWh başına CO2 emisyonu (kg)")
    args = parser.parse_args(argv)
    if args.episodes < 1:
        parser.error("--episodes en az 1 olmalı")
    if args.servers < 1:
        parser.error("--servers en az 1 olmalı")

    telemetry = load_telemetry_csv(args.telemetry) if args.telemetry else None
    env_kwargs: dict[str, object] = {"n_servers": args.servers}
    if telemetry is not None:
        env_kwargs["telemetry"] = telemetry

    if args.benchmark:
        results = benchmark_policies(
            episodes=200,
            train_episodes=args.episodes,
            seed=args.seed,
            **env_kwargs,
        )
        labels = {
            "always_on": "Tüm sunucular açık",
            "reactive": "Reaktif eşik politikası",
            "q_learning": "Q-Learning",
            "double_q": "Double Q-Learning",
        }
        print(f"Benchmark: {args.episodes} eğitim günü, {args.servers} sunucu\n")
        header = f"{'Politika':26}{'Maliyet':>9}{'Enerji kWh':>12}{'Tasarruf':>11}{'Karşılanamayan':>17}"
        print(header)
        for key, label in labels.items():
            r = results[key]
            print(
                f"{label:26}{r['cost']:9.2f}{r['energy_kwh']:12.1f}"
                f"{r['savings_pct']:10.1f}%{r['unserved_pct']:16.2f}%"
            )
        if args.save:
            save_agent: QLearningAgent | DoubleQLearningAgent = (
                DoubleQLearningAgent(seed=args.seed) if args.algo == "double-q" else QLearningAgent(seed=args.seed)
            )
            save_agent.train(EnergyEnv(seed=args.seed, **env_kwargs), args.episodes)
            save_agent.save(args.save)
            print(f"\nQ-tablosu kaydedildi: {args.save}")
        return

    agent: QLearningAgent | DoubleQLearningAgent
    if args.algo == "double-q":
        agent = DoubleQLearningAgent(seed=args.seed)
        policy_label = "Double Q-learning"
    else:
        agent = QLearningAgent(seed=args.seed)
        policy_label = "Q-learning politikası"

    agent.train(EnergyEnv(seed=args.seed, **env_kwargs), args.episodes)
    baseline = evaluate(always_on_policy, seed=args.seed + 1, **env_kwargs)
    optimized = evaluate(agent.greedy, seed=args.seed + 1, **env_kwargs)

    print(f"Eğitim: {args.episodes} gün, {args.servers} sunucu ({args.algo})\n")
    print(f"{'':24}{'Maliyet':>9}{'Enerji kWh':>12}{'Karşılanamayan yük':>21}")
    for name, r in (("Tüm sunucular açık", baseline), (policy_label, optimized)):
        print(f"{name:24}{r['cost']:9.2f}{r['energy_kwh']:12.1f}{r['unserved_pct']:20.2f}%")
    savings = 100 * (baseline["cost"] - optimized["cost"]) / baseline["cost"] if baseline["cost"] > 0 else 0.0
    saved_kwh = max(0.0, baseline["energy_kwh"] - optimized["energy_kwh"])
    saved_co2 = saved_kwh * max(0.0, args.co2_kg_per_kwh)
    print(f"\nMaliyet tasarrufu: %{savings:.1f} | Günlük CO2 azaltımı: {saved_co2:.1f} kg")
    print("\nSaat   Tarife  Yük  Aksiyon  Aktif / Uykuda")
    plan_rows: list[dict[str, object]] = []
    for hour, action, active in daily_schedule(agent, **env_kwargs):
        bar = "#" * active + "." * (args.servers - active)
        hour_tariff = telemetry[hour].tariff if telemetry is not None else tariff(hour)
        hour_demand = telemetry[hour].demand if telemetry is not None else base_demand(hour)
        print(f"{hour:02d}:00  {hour_tariff:.2f}   {hour_demand:4.0f} {ACTION_NAMES[action]:8} {bar}")
        plan_rows.append(
            {
                "hour": hour,
                "tariff": hour_tariff,
                "demand": hour_demand,
                "action": ACTION_NAMES[action],
                "active_servers": active,
                "sleeping_servers": args.servers - active,
            }
        )
    if args.export_plan:
        out_plan = Path(args.export_plan)
        out_plan.parent.mkdir(parents=True, exist_ok=True)
        out_plan.write_text(
            json.dumps(
                {
                    "algo": args.algo,
                    "servers": args.servers,
                    "cost_savings_pct": round(savings, 2),
                    "daily_energy_saved_kwh": round(saved_kwh, 2),
                    "daily_co2_saved_kg": round(saved_co2, 2),
                    "schedule": plan_rows,
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )
        print(f"\nPlan dışa aktarıldı: {args.export_plan}")
    if args.save:
        agent.save(args.save)
        print(f"\nQ-tablosu kaydedildi: {args.save}")


if __name__ == "__main__":
    main()
