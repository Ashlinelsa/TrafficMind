from environment.intersection import (
    Intersection,
    Vehicle
)

from environment.traffic_simulator import TrafficSimulator


def test_vehicle_creation():

    vehicle = Vehicle(
        vehicle_id=1,
        direction="North"
    )

    assert vehicle.vehicle_id == 1
    assert vehicle.direction == "North"
    assert vehicle.is_emergency is False


def test_add_vehicle():

    intersection = Intersection()

    vehicle = Vehicle(
        vehicle_id=1,
        direction="East"
    )

    intersection.add_vehicle(vehicle)

    assert intersection.get_queue_lengths()["East"] == 1


def test_emergency_detection():

    intersection = Intersection()

    emergency = Vehicle(
        vehicle_id=2,
        direction="South",
        is_emergency=True
    )

    intersection.add_vehicle(emergency)

    assert len(intersection.get_emergency_vehicles()) == 1


def test_vehicle_release():

    intersection = Intersection()

    vehicle = Vehicle(
        vehicle_id=3,
        direction="West"
    )

    intersection.add_vehicle(vehicle)

    departed = intersection.release_vehicle("West")

    assert departed.vehicle_id == 3
    assert intersection.total_processed == 1


def test_simulation():

    simulator = TrafficSimulator(seed=42)

    for _ in range(20):
        simulator.step("North")

    assert simulator.simulation_time == 20
    assert len(simulator.get_history()) == 20


if __name__ == "__main__":

    test_vehicle_creation()
    test_add_vehicle()
    test_emergency_detection()
    test_vehicle_release()
    test_simulation()

    print("All Phase 2 tests passed successfully!")