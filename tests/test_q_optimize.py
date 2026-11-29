import pytest


def test_tariff_and_demand_are_sane(qopt):
    assert qopt.tariff(3) < qopt.tariff(10) < qopt.tariff(19)
    assert all(qopt.base_demand(h) > 0 for h in range(24))


def test_env_battery_dynamics(qopt):
    env = qopt.EnergyEnv(capacity_steps=1, step_kwh=20, efficiency=0.8, noise=0.0)
    env.reset()
    demand0 = qopt.base_demand(0)
    state, reward, done, info = env.step(qopt.CHARGE)
    assert state == (1, 1) and not done
    assert info["grid_kwh"] == pytest.approx(demand0 + 25)
    assert reward == pytest.approx(-info["cost"])

    state, _, _, info = env.step(qopt.CHARGE)
    assert state == (2, 1)
    assert info["grid_kwh"] == pytest.approx(qopt.base_demand(1))

    state, _, _, info = env.step(qopt.DISCHARGE)
    assert state == (3, 0)
    assert info["grid_kwh"] == pytest.approx(qopt.base_demand(2) - 20)

    state, _, _, info = env.step(qopt.DISCHARGE)
    assert state == (4, 0)
    assert info["grid_kwh"] == pytest.approx(qopt.base_demand(3))


def test_episode_lasts_24_hours(qopt):
    env = qopt.EnergyEnv(seed=1)
    env.reset()
    steps, done = 0, False
    while not done:
        _, _, done, _ = env.step(qopt.IDLE)
        steps += 1
    assert steps == 24
    assert env.reset() == (0, 0)


def test_q_update_rule(qopt):
    agent = qopt.QLearningAgent(alpha=0.5, gamma=0.9)
    agent.q[(1, 0)] = [1.0, 4.0, 2.0]
    agent.update((0, 0), 1, reward=-2.0, next_state=(1, 0), done=False)
    assert agent.q[(0, 0)][1] == pytest.approx(0.5 * (-2.0 + 0.9 * 4.0))
    agent.update((0, 0), 2, reward=-2.0, next_state=(1, 0), done=True)
    assert agent.q[(0, 0)][2] == pytest.approx(-1.0)
    assert agent.greedy((1, 0)) == 1


def test_evaluate_is_reproducible(qopt):
    assert qopt.evaluate(qopt.idle_policy, episodes=5, seed=3) == qopt.evaluate(qopt.idle_policy, episodes=5, seed=3)


def test_trained_agent_beats_baseline(qopt, tmp_path):
    agent = qopt.QLearningAgent(seed=0)
    agent.train(qopt.EnergyEnv(seed=0), episodes=4000)
    baseline = qopt.evaluate(qopt.idle_policy, episodes=50, seed=1)
    optimized = qopt.evaluate(agent.greedy, episodes=50, seed=1)
    assert optimized < baseline * 0.92

    plan = qopt.daily_schedule(agent)
    assert len(plan) == 24
    peak_actions = [a for h, a, _ in plan if 17 <= h < 22]
    assert qopt.CHARGE not in peak_actions and qopt.DISCHARGE in peak_actions

    path = tmp_path / "q.json"
    agent.save(path)
    restored = qopt.QLearningAgent()
    restored.load(path)
    assert restored.q == agent.q
