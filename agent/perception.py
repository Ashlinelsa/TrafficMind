class TrafficPerception:

    DIRECTIONS = ["North", "South", "East", "West"]

    def observe(self, intersection):

        roads = {}
        emergencies = []

        for direction in self.DIRECTIONS:

            queue = intersection.queues[direction]

            vehicle_count = len(queue)

            total_wait = sum(
                vehicle.waiting_time
                for vehicle in queue
            )

            oldest_wait = max(
                (
                    vehicle.waiting_time
                    for vehicle in queue
                ),
                default=0
            )

            emergency_count = sum(
                1 for vehicle in queue
                if vehicle.is_emergency
            )

            roads[direction] = {
                "vehicle_count": vehicle_count,
                "total_waiting_time": total_wait,
                "oldest_waiting_time": oldest_wait,
                "emergency_count": emergency_count
            }

            for vehicle in queue:

                if vehicle.is_emergency:

                    emergencies.append({
                        "vehicle_id": vehicle.vehicle_id,
                        "direction": direction,
                        "waiting_time": vehicle.waiting_time
                    })

        return {
            "simulation_time": None,
            "roads": roads,
            "emergencies": emergencies,
            "total_vehicles": intersection.get_total_vehicles()
        }