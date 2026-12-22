from dataclasses import dataclass, field
from datetime import UTC, datetime
from typing import Any

import numpy as np

from sensor_controller.protocol.commands import Command, Status


@dataclass(frozen=True)
class Request:
    """A command for the sensor, with its data if it needs any."""

    command: Command
    data: Any = None


@dataclass(frozen=True)
class Reply:
    """The sensor's answer, with its data if there is any."""

    status: Status
    data: Any = None


@dataclass(frozen=True)
class Telemetry:
    exposure_us: int
    temperature_c: float
    has_fault: bool


@dataclass(frozen=True, eq=False)
class Frame:
    pixels: np.ndarray
    exposure_us: int
    bit_depth: int
    captured_at: datetime = field(default_factory=lambda: datetime.now(UTC))

    @property
    def width(self) -> int:
        return len(self.pixels[0])

    @property
    def height(self) -> int:
        return len(self.pixels)
