from agent.perception import TrafficPerception
from agent.decision_engine import DecisionEngine
from algorithms.signal_controller import SignalController


class TrafficAgent:

    def __init__(self, simulator):

        self.simulator = simulator
        self.perception = TrafficPerception()
        self.decision_engine = DecisionEngine()
        self.signal_controller = SignalController()

        self.current_direction = None
        self.green_remaining = 0

        self.last_decision = None
        self.decision_history = []

    def step(self):

        observation = self.perception.observe(
            self.simulator.intersection
        )

        emergency_directions = {
            vehicle["direction"]
            for vehicle in observation["emergencies"]
        }

        emergency_override = (
            bool(emergency_directions)
            and self.current_direction not in emergency_directions
        )

        should_decide = (
            self.current_direction is None
            or self.green_remaining <= 0
            or emergency_override
        )

        if should_decide:

            decision = self.decision_engine.decide(observation)

            self.last_decision = decision
            self.current_direction = decision["direction"]
            self.green_remaining = decision["green_duration"]

            if self.current_direction is not None:

                self.decision_history.append({
                    "time": self.simulator.simulation_time,
                    "direction": self.current_direction,
                    "duration": self.green_remaining,
                    "decision_type": decision["decision_type"],
                    "reason": decision["reason"]
                })

        signal = self.signal_controller.update(
            self.current_direction
        )

        result = self.simulator.step(
            signal["direction"]
        )

        if signal["state"] == "GREEN" and self.green_remaining > 0:
            self.green_remaining -= 1

        result["signal_state"] = signal["state"]
        result["signal_direction"] = signal["direction"]
        result["target_direction"] = signal["target_direction"]
        result["signal_remaining"] = signal["remaining"]
        result["agent_decision"] = self.last_decision
        result["green_remaining"] = self.green_remaining

        return result

    def get_decision_history(self):

        return self.decision_history

    def reset(self):

        self.simulator.reset()
        self.signal_controller.reset()

        self.current_direction = None
        self.green_remaining = 0
        self.last_decision = None
        self.decision_history = []