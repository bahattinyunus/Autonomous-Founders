import pytest


def test_tariff_and_demand_are_sane(qopt):
    assert qopt.tariff(3) < qopt.tariff(10) < qopt.tariff(19)
    assert all(qopt.base_demand(h) > 0 for h in range(24))
    assert qopt.base_demand(3) < qopt.base_demand(15)


def test_env_sleep_and_wake_dynamics(qopt):
    env = qopt.EnergyEnv(n_servers=2, capacity=1000, idle_kwh=2, dynamic_kwh=0, sleep_kwh=0.5,
                         wake_kwh=1, noise=0.0)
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
