class SignalController:

    YELLOW_DURATION = 2
    ALL_RED_DURATION = 1

    def __init__(self):

        self.state = "ALL_RED"
        self.active_direction = None
        self.target_direction = None
        self.remaining = 0

    def update(self, requested_direction):

        # Initial state: safely activate the first requested road.
        if self.active_direction is None and self.state == "ALL_RED":

            if self.remaining > 0:
                self.remaining -= 1

            if self.remaining == 0 and requested_direction is not None:
                self.active_direction = requested_direction
                self.state = "GREEN"

        elif self.state == "GREEN":

            if requested_direction != self.active_direction:

                self.target_direction = requested_direction
                self.state = "YELLOW"
                self.remaining = self.YELLOW_DURATION

        elif self.state == "YELLOW":

            self.remaining -= 1

            if self.remaining <= 0:
                self.active_direction = None
                self.state = "ALL_RED"
                self.remaining = self.ALL_RED_DURATION

        elif self.state == "ALL_RED":

            self.remaining -= 1

            if self.remaining <= 0:

                if requested_direction is not None:
                    self.active_direction = requested_direction
                    self.state = "GREEN"
                    self.target_direction = None
                else:
                    self.remaining = 0

        return {
            "state": self.state,
            "direction": (
                self.active_direction
                if self.state == "GREEN"
                else None
            ),
            "target_direction": self.target_direction,
            "remaining": self.remaining
        }

    def reset(self):

        self.state = "ALL_RED"
        self.active_direction = None
        self.target_direction = None
        self.remaining = 0