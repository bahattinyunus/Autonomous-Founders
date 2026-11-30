from pathlib import Path

import pytest


def _sample_csv_path(qopt) -> Path:
    return Path(qopt.__file__).resolve().parent / "samples" / "datacenter_telemetry.csv"


def test_tariff_and_demand_are_sane(qopt):
    assert qopt.tariff(3) < qopt.tariff(10) < qopt.tariff(19)
    assert all(qopt.base_demand(h) > 0 for h in range(24))
    assert qopt.base_demand(3) < qopt.base_demand(15)


def test_env_sleep_and_wake_dynamics(qopt):
    env = qopt.EnergyEnv(
        n_servers=2,
        capacity=1000,
        idle_kwh=2,
        dynamic_kwh=0,
        sleep_kwh=0.5,
        wake_kwh=1,
        noise=0.0,
    )
    assert env.reset() == (0, 2)

    state, reward, done, info = env.step(qopt.HOLD)
    assert state == (1, 2) and not done
    assert info["energy_kwh"] == pytest.approx(4.0)
    assert reward == pytest.approx(-info["cost"])

    state, _, _, info = env.step(qopt.SLEEP)
    assert state == (2, 1)
    assert info["energy_kwh"] == pytest.approx(2.5)

    state, _, _, info = env.step(qopt.SLEEP)
    assert state == (3, 1)

    state, _, _, info = env.step(qopt.WAKE)
    assert state == (4, 2)
    assert info["energy_kwh"] == pytest.approx(5.0)

    state, _, _, _ = env.step(qopt.WAKE)
    assert state == (5, 2)


def test_unserved_load_is_penalized(qopt):
    env = qopt.EnergyEnv(n_servers=2, capacity=50, unserved_penalty=1.0, noise=0.0)
    env.reset()
    _, reward, _, info = env.step(qopt.HOLD)
    assert info["unserved"] == pytest.approx(qopt.base_demand(0) - 100)
    assert reward == pytest.approx(-(info["cost"] + info["unserved"]))


def test_episode_lasts_24_hours(qopt):
    env = qopt.EnergyEnv(seed=1)
    env.reset()
    steps, done = 0, False
    while not done:
        _, _, done, _ = env.step(qopt.SLEEP)
        steps += 1
    assert steps == 24
    assert env.active == 1
    assert env.reset() == (0, env.n_servers)


def test_q_update_rule(qopt):
    agent = qopt.QLearningAgent(alpha=0.5, gamma=0.9)
    agent.q[(1, 0)] = [1.0, 4.0, 2.0]
    agent.update((0, 0), 1, reward=-2.0, next_state=(1, 0), done=False)
    assert agent.q[(0, 0)][1] == pytest.approx(0.5 * (-2.0 + 0.9 * 4.0))
    agent.update((0, 0), 2, reward=-2.0, next_state=(1, 0), done=True)
    assert agent.q[(0, 0)][2] == pytest.approx(-1.0)
    assert agent.greedy((1, 0)) == 1


def test_evaluate_is_reproducible(qopt):
    first = qopt.evaluate(qopt.always_on_policy, episodes=5, seed=3)
    assert first == qopt.evaluate(qopt.always_on_policy, episodes=5, seed=3)
    assert first["unserved_pct"] == 0.0


def test_trained_agent_beats_always_on(qopt, tmp_path):
    agent = qopt.QLearningAgent(seed=0)
    agent.train(qopt.EnergyEnv(seed=0), episodes=4000)
    baseline = qopt.evaluate(qopt.always_on_policy, episodes=50, seed=1)
    optimized = qopt.evaluate(agent.greedy, episodes=50, seed=1)
    assert optimized["cost"] < baseline["cost"] * 0.92
    assert optimized["energy_kwh"] < baseline["energy_kwh"]
    assert optimized["unserved_pct"] < 1.0

    plan = qopt.daily_schedule(agent)
    assert len(plan) == 24
    active = {hour: n for hour, _, n in plan}
    assert active[4] < active[15]

    path = tmp_path / "q.json"
    agent.save(path)
    restored = qopt.QLearningAgent()
    restored.load(path)
    assert restored.q == agent.q


def test_load_telemetry_csv_and_validation(qopt, tmp_path):
    rows = qopt.load_telemetry_csv(_sample_csv_path(qopt))
    assert len(rows) == 24
    assert [r.hour for r in rows] == list(range(24))
    assert all(r.demand > 0 and r.tariff > 0 for r in rows)
    assert any(r.ambient_c > 22.0 for r in rows)
    assert rows[3].demand < rows[14].demand

    unordered = tmp_path / "unordered.csv"
    lines = ["hour,demand,tariff"] + [f"{h},{200 + h},0.10" for h in reversed(range(24))]
    unordered.write_text("\n".join(lines) + "\n", encoding="utf-8")
    parsed = qopt.load_telemetry_csv(unordered)
    assert [r.hour for r in parsed] == list(range(24))
    assert all(r.ambient_c == pytest.approx(22.0) for r in parsed)

    short_csv = tmp_path / "short.csv"
    short_csv.write_text("hour,demand,tariff\n0,100,0.1\n1,120,0.1\n", encoding="utf-8")
    with pytest.raises(ValueError, match="24 saat"):
        qopt.load_telemetry_csv(short_csv)

    missing_col = tmp_path / "missing.csv"
    missing_col.write_text("hour,demand\n" + "\n".join(f"{h},100" for h in range(24)), encoding="utf-8")
    with pytest.raises(ValueError, match="eksik"):
        qopt.load_telemetry_csv(missing_col)

    dup_hour = tmp_path / "dup.csv"
    dup_rows = ["0,100,0.1"] + [f"{h},100,0.1" for h in range(1, 23)] + ["5,100,0.1"]
    dup_hour.write_text("hour,demand,tariff\n" + "\n".join(dup_rows), encoding="utf-8")
    with pytest.raises(ValueError, match="0..23"):
        qopt.load_telemetry_csv(dup_hour)

    neg_csv = tmp_path / "neg.csv"
    neg_rows = [f"{h},{-10 if h == 0 else 100},0.1" for h in range(24)]
    neg_csv.write_text("hour,demand,tariff\n" + "\n".join(neg_rows), encoding="utf-8")
    with pytest.raises(ValueError, match="negatif"):
        qopt.load_telemetry_csv(neg_csv)


def test_pue_cooling_multiplier_effect(qopt):
    cool_rows = [qopt.TelemetryRow(hour=h, demand=400.0, tariff=0.20, ambient_c=20.0) for h in range(24)]
    hot_rows = [qopt.TelemetryRow(hour=h, demand=400.0, tariff=0.20, ambient_c=32.0) for h in range(24)]

    cool_env = qopt.EnergyEnv(telemetry=cool_rows, noise=0.0)
    hot_env = qopt.EnergyEnv(telemetry=hot_rows, noise=0.0)
    cool_env.reset()
    hot_env.reset()

    _, cool_reward, _, cool_info = cool_env.step(qopt.HOLD)
    _, hot_reward, _, hot_info = hot_env.step(qopt.HOLD)

    expected_pue = 1.0 + (32.0 - 22.0) * 0.015
    assert cool_info["pue"] == pytest.approx(1.0)
    assert hot_info["pue"] == pytest.approx(expected_pue)
    assert hot_info["energy_kwh"] == pytest.approx(cool_info["energy_kwh"] * expected_pue)
    assert hot_info["cost"] == pytest.approx(cool_info["cost"] * expected_pue)
    assert hot_reward < cool_reward


def test_double_q_update_decouples_selection_and_evaluation(qopt):
    agent = qopt.DoubleQLearningAgent(alpha=0.5, gamma=0.9, seed=0)
    # q_a selects action 1 (value 10.0), but evaluates it using q_b[1] == 2.0 (not 10.0!)
    agent.q_a[(1, 4)] = [1.0, 10.0, 3.0]
    agent.q_b[(1, 4)] = [5.0, 2.0, 8.0]

    agent.update((0, 4), 0, reward=-1.0, next_state=(1, 4), done=False, update_a=True)
    assert agent.q_a[(0, 4)][0] == pytest.approx(0.5 * (-1.0 + 0.9 * 2.0))

    # q_b selects action 2 (value 8.0), and evaluates it using q_a[2] == 3.0
    agent.update((0, 4), 2, reward=-1.0, next_state=(1, 4), done=False, update_a=False)
    assert agent.q_b[(0, 4)][2] == pytest.approx(0.5 * (-1.0 + 0.9 * 3.0))

    # Combined values at (1, 4): [6.0, 12.0, 11.0] -> greedy picks action 1
    assert agent.greedy((1, 4)) == 1


def test_double_q_convergence_and_persistence(qopt, tmp_path):
    telemetry = qopt.load_telemetry_csv(_sample_csv_path(qopt))
    agent = qopt.DoubleQLearningAgent(seed=7)
    agent.train(qopt.EnergyEnv(seed=7, telemetry=telemetry), episodes=4500)

    baseline = qopt.evaluate(qopt.always_on_policy, episodes=50, seed=8, telemetry=telemetry)
    optimized = qopt.evaluate(agent.greedy, episodes=50, seed=8, telemetry=telemetry)
    assert optimized["cost"] < baseline["cost"] * 0.92
    assert optimized["energy_kwh"] < baseline["energy_kwh"]
    assert optimized["unserved_pct"] < 1.0

    plan = qopt.daily_schedule(agent, telemetry=telemetry)
    assert len(plan) == 24
    active = {hour: n for hour, _, n in plan}
    assert active[3] < active[14]

    save_path = tmp_path / "double_q.json"
    agent.save(save_path)
    restored = qopt.DoubleQLearningAgent()
    restored.load(save_path)
    assert restored.q_a == agent.q_a
    assert restored.q_b == agent.q_b


def test_reactive_policy_and_benchmark_policies(qopt):
    telemetry = qopt.load_telemetry_csv(_sample_csv_path(qopt))
    reactive = qopt.reactive_threshold_policy(capacity=100.0, n_servers=8, telemetry=telemetry)
    assert reactive((3, 8)) == qopt.SLEEP
    assert reactive((14, 2)) == qopt.WAKE

    results = qopt.benchmark_policies(episodes=50, train_episodes=3500, seed=11, telemetry=telemetry)
    assert set(results.keys()) == {"always_on", "reactive", "q_learning", "double_q"}

    again = qopt.benchmark_policies(episodes=50, train_episodes=3500, seed=11, telemetry=telemetry)
    assert results == again

    always_cost = results["always_on"]["cost"]
    assert results["always_on"]["savings_pct"] == pytest.approx(0.0)
    for name in ("reactive", "q_learning", "double_q"):
        assert results[name]["cost"] < always_cost
        assert results[name]["savings_pct"] > 5.0
        assert results[name]["unserved_pct"] < 2.0


def test_cli_telemetry_double_q_and_benchmark(qopt, tmp_path, capsys):
    csv_path = str(_sample_csv_path(qopt))
    out_json = tmp_path / "cli_dq.json"

    qopt.main(["--episodes", "300", "--algo", "double-q", "--telemetry", csv_path, "--save", str(out_json)])
    captured = capsys.readouterr().out
    assert "Double Q-learning" in captured
    assert out_json.exists()

    qopt.main(["--episodes", "300", "--benchmark", "--telemetry", csv_path])
    bench_out = capsys.readouterr().out
    assert "Benchmark:" in bench_out
    assert "Double Q-Learning" in bench_out
    assert "Reaktif eşik politikası" in bench_out


def test_greedy_does_not_mutate_q_and_zero_demand_eval(qopt, tmp_path):
    agent = qopt.QLearningAgent(seed=1)
    assert agent.greedy((99, 1)) == qopt.HOLD
    assert (99, 1) not in agent.q

    zero_telemetry = [qopt.TelemetryRow(hour=h, demand=0.0, tariff=0.1, ambient_c=22.0) for h in range(24)]
    res = qopt.evaluate(qopt.always_on_policy, episodes=2, seed=1, telemetry=zero_telemetry)
    assert res["unserved_pct"] == 0.0

    nested_save = tmp_path / "nested" / "dir" / "q.json"
    qopt.main(["--episodes", "20", "--benchmark", "--save", str(nested_save)])
    assert nested_save.exists()

    plan_file = tmp_path / "plan.json"
    qopt.main(["--episodes", "50", "--export-plan", str(plan_file), "--co2-kg-per-kwh", "0.5"])
    assert plan_file.exists()
