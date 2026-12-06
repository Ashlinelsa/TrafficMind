from algorithms.signal_optimizer import SignalOptimizer
from algorithms.emergency_priority import EmergencyPriority


class DecisionEngine:

    def __init__(self):

        self.optimizer = SignalOptimizer()
        self.emergency_handler = EmergencyPriority()

    def decide(self, observation):

        emergency_direction = (
            self.emergency_handler.get_priority_direction(
                observation
            )
        )

        if emergency_direction is not None:

            scores = self.optimizer.calculate_scores(
                observation
            )

            return {
                "direction": emergency_direction,
                "green_duration": self.optimizer.MAX_GREEN_TIME,
                "scores": scores,
                "reason": (
                    f"Emergency vehicle detected on "
                    f"{emergency_direction} road. "
                    f"Emergency priority activated."
                ),
                "decision_type": "Emergency Priority"
            }

        direction, scores = (
            self.optimizer.select_best_direction(
                observation
            )
        )

        if direction is None:

            return {
                "direction": None,
                "green_duration": 0,
                "scores": scores,
                "reason": "No vehicles detected. Signals remain idle.",
                "decision_type": "Idle"
            }

        duration = self.optimizer.calculate_green_duration(
            direction,
            observation
        )

        traffic = observation["roads"][direction]

        reason = (
            f"{direction} road selected because it has "
            f"{traffic['vehicle_count']} waiting vehicles "
            f"and a congestion score of {scores[direction]}."
        )

        return {
            "direction": direction,
            "green_duration": duration,
            "scores": scores,
            "reason": reason,
            "decision_type": "Adaptive Traffic Control"
        }