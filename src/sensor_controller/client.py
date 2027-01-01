from typing import Any

from sensor_controller.errors import CommunicationError, SensorFaultError
from sensor_controller.links.base import SensorLink
from sensor_controller.protocol.commands import Command, Status
from sensor_controller.protocol.messages import Frame, Reply, Request, Telemetry

MAX_ATTEMPTS = 3


class SensorClient:
    def __init__(self, link: SensorLink) -> None:
        self._link = link

    def set_exposure(self, exposure_us: int) -> int:
        return self._send(Request(Command.SET_EXPOSURE, exposure_us))

    def get_telemetry(self) -> Telemetry:
        return self._send(Request(Command.GET_TELEMETRY))

    def capture(self) -> Frame:
        return self._send(Request(Command.CAPTURE))

    def _send(self, request: Request) -> Any:
        reply = self._exchange(request)

        if reply.status is Status.FAULT:
            raise SensorFaultError(f"Sensor refused {request.command.value}")

        return reply.data

    def _exchange(self, request: Request) -> Reply:
        for _ in range(MAX_ATTEMPTS):
            try:
                return self._link.send(request)
            except TimeoutError:
                continue

        raise CommunicationError(f"No reply after {MAX_ATTEMPTS} attempts")
