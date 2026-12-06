class EmergencyPriority:

    @staticmethod
    def get_priority_direction(observation):

        emergencies = observation["emergencies"]

        if not emergencies:
            return None

        # Give priority to the emergency vehicle
        # that has waited the longest.
        selected = max(
            emergencies,
            key=lambda vehicle: vehicle["waiting_time"]
        )

        return selected["direction"]

    @staticmethod
    def has_emergency(observation):

        return len(observation["emergencies"]) > 0