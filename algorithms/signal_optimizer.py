class SignalOptimizer:

    DIRECTIONS = ["North", "South", "East", "West"]

    MIN_GREEN_TIME = 5
    MAX_GREEN_TIME = 20

    def calculate_scores(self, observation):

        scores = {}

        for direction in self.DIRECTIONS:

            traffic = observation["roads"][direction]

            vehicle_count = traffic["vehicle_count"]
            total_wait = traffic["total_waiting_time"]
            oldest_wait = traffic["oldest_waiting_time"]

            score = (
                vehicle_count * 3.0
                + total_wait * 0.12
                + oldest_wait * 0.25
            )

            if traffic["emergency_count"] > 0:
                score += 1000

            scores[direction] = round(score, 2)

        return scores

    def select_best_direction(self, observation):

        scores = self.calculate_scores(observation)

        if sum(
            road["vehicle_count"]
            for road in observation["roads"].values()
        ) == 0:

            return None, scores

        best_direction = max(
            self.DIRECTIONS,
            key=lambda direction: scores[direction]
        )

        return best_direction, scores

    def calculate_green_duration(
        self,
        direction,
        observation
    ):

        if direction is None:
            return 0

        traffic = observation["roads"][direction]

        vehicle_count = traffic["vehicle_count"]

        if traffic["emergency_count"] > 0:
            return self.MAX_GREEN_TIME

        duration = (
            self.MIN_GREEN_TIME + vehicle_count * 1.5
        )

        duration = max(
            self.MIN_GREEN_TIME,
            min(self.MAX_GREEN_TIME, duration)
        )

        return round(duration)