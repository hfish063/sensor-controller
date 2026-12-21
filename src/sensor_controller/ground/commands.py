from enum import Enum


class GroundCommand(Enum):
    """A command the ground can send. Values are the strings the ground uses."""

    SET_EXPOSURE = "set_exposure"
    CAPTURE = "capture"
    HEALTH_CHECK = "health_check"
