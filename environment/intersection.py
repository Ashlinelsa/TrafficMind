from collections import deque
from dataclasses import dataclass, field
from typing import Optional


DIRECTIONS = ("North", "South", "East", "West")


@dataclass
class Vehicle:
    vehicle_id: int
    direction: str
    is_emergency: bool = False
    waiting_time: int = 0

    def __post_init__(self):

        if self.direction not in DIRECTIONS:
            raise ValueError(
                f"Invalid direction: {self.direction}"
            )


@dataclass
class Intersection:

    queues: dict = field(
        default_factory=lambda: {
            direction: deque()
            for direction in DIRECTIONS
        }
    )

    current_signal: Optional[str] = None
    total_generated: int = 0
    total_processed: int = 0

    def add_vehicle(self, vehicle: Vehicle):

        if vehicle.direction not in DIRECTIONS:
            raise ValueError("Invalid vehicle direction.")

        self.queues[vehicle.direction].append(vehicle)
        self.total_generated += 1

    def update_waiting_times(self):

        for queue in self.queues.values():

            for vehicle in queue:
                vehicle.waiting_time += 1

    def release_vehicle(
        self,
        direction: str,
        count_processed=True
    ):

        if direction not in DIRECTIONS:
            raise ValueError("Invalid signal direction.")

        queue = self.queues[direction]

        if not queue:
            return None

        # Check whether an emergency vehicle is waiting
        emergency_vehicle = None

        for vehicle in queue:
            if vehicle.is_emergency:
                emergency_vehicle = vehicle
                break

        # Give emergency vehicles priority
        if emergency_vehicle is not None:
            queue.remove(emergency_vehicle)
            vehicle = emergency_vehicle

        else:
            vehicle = queue.popleft()

        if count_processed:
            self.total_processed += 1

        return vehicle
    def mark_processed(self):

        self.total_processed += 1

    def get_queue_lengths(self):

        return {
            direction: len(self.queues[direction])
            for direction in DIRECTIONS
        }

    def get_total_vehicles(self):

        return sum(
            len(queue)
            for queue in self.queues.values()
        )

    def get_emergency_vehicles(self):

        emergencies = []

        for direction, queue in self.queues.items():

            for vehicle in queue:

                if vehicle.is_emergency:
                    emergencies.append(vehicle)

        return emergencies

    def get_average_waiting_time(self):

        vehicles = [
            vehicle
            for queue in self.queues.values()
            for vehicle in queue
        ]

        if not vehicles:
            return 0.0

        return sum(
            vehicle.waiting_time
            for vehicle in vehicles
        ) / len(vehicles)

    def set_signal(self, direction: str):

        if direction is not None and direction not in DIRECTIONS:
            raise ValueError("Invalid signal direction.")

        self.current_signal = direction

    def get_state(self):

        return {
            "queues": self.get_queue_lengths(),
            "current_signal": self.current_signal,
            "total_vehicles": self.get_total_vehicles(),
            "total_generated": self.total_generated,
            "total_processed": self.total_processed,
            "average_waiting_time": self.get_average_waiting_time()
        }