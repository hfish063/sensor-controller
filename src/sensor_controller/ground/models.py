from dataclasses import dataclass
from enum import Enum
from typing import Any

from sensor_controller.protocol.messages import Telemetry


class Health(Enum):
    NOMINAL = "nominal"
    FAULT = "fault"  # Temperature exceeds limit, so the sensor refuses to capture.
    OFFLINE = "offline"  # The sensor does not answer.


@dataclass(frozen=True)
class GroundReply:
    ok: bool
    data: Any = None
    error: str | None = None


@dataclass(frozen=True)
class SensorHealth:
    health: Health
    telemetry: Telemetry | None = None
