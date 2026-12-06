from algorithms.signal_controller import SignalController


def test_initial_green():

    controller = SignalController()

    result = controller.update("North")

    assert result["state"] == "GREEN"
    assert result["direction"] == "North"


def test_green_changes_to_yellow():

    controller = SignalController()

    controller.update("North")

    result = controller.update("East")

    assert result["state"] == "YELLOW"
    assert result["direction"] is None


def test_yellow_changes_to_all_red():

    controller = SignalController()

    controller.update("North")

    controller.update("East")
    controller.update("East")

    result = controller.update("East")

    assert result["state"] == "ALL_RED"
    assert result["direction"] is None


def test_all_red_changes_to_new_green():

    controller = SignalController()

    controller.update("North")
    controller.update("East")
    controller.update("East")
    controller.update("East")

    result = controller.update("East")

    assert result["state"] == "GREEN"
    assert result["direction"] == "East"


def test_reset():

    controller = SignalController()

    controller.update("North")
    controller.reset()

    assert controller.state == "ALL_RED"
    assert controller.active_direction is None


if __name__ == "__main__":

    test_initial_green()
    test_green_changes_to_yellow()
    test_yellow_changes_to_all_red()
    test_all_red_changes_to_new_green()
    test_reset()

    print("All signal controller tests passed!")