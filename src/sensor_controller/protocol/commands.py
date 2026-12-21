from enum import Enum


class Command(Enum):
    SET_EXPOSURE = "set_exposure"
    GET_TELEMETRY = "get_telemetry"
    CAPTURE = "capture"


class Status(Enum):
    OK = "ok"
    FAULT = "fault"
