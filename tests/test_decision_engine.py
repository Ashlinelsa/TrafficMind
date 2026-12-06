from environment.intersection import (
    Intersection,
    Vehicle
)

from agent.perception import TrafficPerception
from agent.decision_engine import DecisionEngine
from environment.traffic_simulator import TrafficSimulator
from agent.traffic_agent import TrafficAgent


def create_observation():

    intersection = Intersection()

    for i in range(8):
        intersection.add_vehicle(
            Vehicle(i + 1, "North")
        )

    for i in range(3):
        intersection.add_vehicle(
            Vehicle(i + 20, "East")
        )

    perception = TrafficPerception()

    return perception.observe(intersection)


def test_perception_detects_traffic():

    observation = create_observation()

    assert observation["roads"]["North"]["vehicle_count"] == 8
    assert observation["roads"]["East"]["vehicle_count"] == 3


def test_agent_selects_congested_road():

    observation = create_observation()

    engine = DecisionEngine()

    decision = engine.decide(observation)

    assert decision["direction"] == "North"
    assert decision["decision_type"] == "Adaptive Traffic Control"


def test_emergency_priority():

    intersection = Intersection()

    intersection.add_vehicle(
        Vehicle(1, "North")
    )

    intersection.add_vehicle(
        Vehicle(2, "East", is_emergency=True)
    )

    observation = TrafficPerception().observe(intersection)

    decision = DecisionEngine().decide(observation)

    assert decision["direction"] == "East"
    assert decision["decision_type"] == "Emergency Priority"


def test_adaptive_green_duration():

    observation = create_observation()

    engine = DecisionEngine()

    decision = engine.decide(observation)

    assert 5 <= decision["green_duration"] <= 20


def test_autonomous_agent():

    simulator = TrafficSimulator(seed=42)

    simulator.intersection.add_vehicle(
        Vehicle(1, "North")
    )

    agent = TrafficAgent(simulator)

    result = agent.step()

    assert result["signal"] == "North"
    assert result["agent_decision"] is not None


def test_agent_records_decisions():

    simulator = TrafficSimulator(seed=42)

    simulator.intersection.add_vehicle(
        Vehicle(1, "West")
    )

    agent = TrafficAgent(simulator)

    agent.step()

    assert len(agent.get_decision_history()) >= 1


if __name__ == "__main__":

    test_perception_detects_traffic()
    test_agent_selects_congested_road()
    test_emergency_priority()
    test_adaptive_green_duration()
    test_autonomous_agent()
    test_agent_records_decisions()

    print("All decision engine tests passed!")