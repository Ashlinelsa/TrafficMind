import random

from environment.intersection import (
    DIRECTIONS,
    Intersection,
    Vehicle
)


class VehicleGenerator:

    def __init__(
        self,
        arrival_rates=None,
        emergency_probability=0.015,
        seed=None
    ):

        self.random = random.Random(seed)

        self.arrival_rates = arrival_rates or {
            "North": 0.35,
            "South": 0.30,
            "East": 0.25,
            "West": 0.20
        }

        self.emergency_probability = emergency_probability
        self.next_vehicle_id = 1

        self._validate_configuration()

    def _validate_configuration(self):

        if set(self.arrival_rates.keys()) != set(DIRECTIONS):
            raise ValueError(
                "Arrival rates must be provided for all four directions."
            )

        for direction, rate in self.arrival_rates.items():

            if not 0 <= rate <= 1:
                raise ValueError(
                    f"Invalid arrival rate for {direction}"
                )

        if not 0 <= self.emergency_probability <= 1:
            raise ValueError(
                "Emergency probability must be between 0 and 1."
            )

    def generate_vehicle(self, direction):

        is_emergency = (
            self.random.random() < self.emergency_probability
        )

        vehicle = Vehicle(
            vehicle_id=self.next_vehicle_id,
            direction=direction,
            is_emergency=is_emergency
        )

        self.next_vehicle_id += 1

        return vehicle

    def generate_vehicles(self, intersection: Intersection):

        generated = []

        for direction in DIRECTIONS:

            probability = self.arrival_rates[direction]

            if self.random.random() < probability:

                vehicle = self.generate_vehicle(direction)

                intersection.add_vehicle(vehicle)

                generated.append(vehicle)

        return generated

    def update_arrival_rates(self, new_rates):

        self.arrival_rates = new_rates

        self._validate_configuration()