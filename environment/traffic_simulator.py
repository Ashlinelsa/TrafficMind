from environment.intersection import Intersection
from environment.vehicle_generator import VehicleGenerator


class TrafficSimulator:

    VEHICLE_TRAVEL_STEPS = 5

    def __init__(
        self,
        arrival_rates=None,
        emergency_probability=0.015,
        seed=None
    ):

        self.intersection = Intersection()

        self.vehicle_generator = VehicleGenerator(
            arrival_rates=arrival_rates,
            emergency_probability=emergency_probability,
            seed=seed
        )

        self.simulation_time = 0
        self.history = []

        # Vehicles currently travelling through the intersection
        self.moving_vehicles = []

    def update_moving_vehicles(self):

        completed = []

        for vehicle in self.moving_vehicles:

            vehicle["progress"] += 1

            if vehicle["progress"] >= self.VEHICLE_TRAVEL_STEPS:

                completed.append(vehicle)

        for vehicle in completed:

            self.moving_vehicles.remove(vehicle)

            self.intersection.mark_processed()

    def start_vehicle_movement(self, direction):

        # No vehicle can enter during yellow or all-red
        if direction is None:
            return None

        # Only one vehicle can occupy the intersection at a time
        if len(self.moving_vehicles) > 0:
            return None

        # Release a vehicle only from the selected green direction
        vehicle = self.intersection.release_vehicle(
            direction,
            count_processed=False
        )

        if vehicle is None:
            return None

        moving_vehicle = {
            "vehicle_id": vehicle.vehicle_id,
            "direction": vehicle.direction,
            "is_emergency": vehicle.is_emergency,
            "waiting_time": vehicle.waiting_time,
            "progress": 0
        }

        self.moving_vehicles.append(moving_vehicle)

        return vehicle
    def step(self, signal_direction=None):

        self.intersection.set_signal(signal_direction)

        self.simulation_time += 1

        # Update vehicles already travelling
        self.update_moving_vehicles()

        # Update waiting times
        self.intersection.update_waiting_times()

        # Generate new vehicles
        generated = self.vehicle_generator.generate_vehicles(
            self.intersection
        )

        # Release one vehicle onto the road
        departed = self.start_vehicle_movement(
            signal_direction
        )

        state = self.intersection.get_state()

        result = {
            "time": self.simulation_time,

            "signal": signal_direction,

            "generated": [
                vehicle.vehicle_id
                for vehicle in generated
            ],

            "departed": (
                departed.vehicle_id if departed else None
            ),

            "departed_emergency": (
                departed.is_emergency if departed else False
            ),

            "queues": state["queues"],

            "total_vehicles": (
                state["total_vehicles"]
                + len(self.moving_vehicles)
            ),

            "total_generated": state["total_generated"],

            "total_processed": state["total_processed"],

            "average_waiting_time": (
                state["average_waiting_time"]
            ),

            "emergency_vehicles": len(
                self.intersection.get_emergency_vehicles()
            ),

            "moving_vehicles": len(self.moving_vehicles)
        }

        self.history.append(result)

        return result

    def get_current_state(self):

        state = self.intersection.get_state()

        state["moving_vehicles"] = len(
            self.moving_vehicles
        )

        state["total_vehicles"] += len(
            self.moving_vehicles
        )

        return state

    def get_history(self):

        return self.history

    def reset(self):

        arrival_rates = (
            self.vehicle_generator.arrival_rates.copy()
        )

        emergency_probability = (
            self.vehicle_generator.emergency_probability
        )

        self.__init__(
            arrival_rates=arrival_rates,
            emergency_probability=emergency_probability
        )