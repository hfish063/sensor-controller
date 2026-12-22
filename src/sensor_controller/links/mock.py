from sensor_controller.links.base import SensorLink
from sensor_controller.protocol.commands import Command, Status
from sensor_controller.protocol.messages import Frame, Reply, Request, Telemetry

FAULT_TEMPERATURE_C = 85.0
BIT_DEPTH = 12


class MockSensorLink(SensorLink):
    """In-memory stand-in for the link to the sensor: answers requests without hardware."""

    def __init__(self) -> None:
        # Test control on the mock link. Says how many of the next replies should go missing.
        self.replies_to_drop = 0
        self.temperature_c = 35.0
        self.exposure_us = 10000

    def send(self, request: Request) -> Reply:
        if self.replies_to_drop > 0:
            self.replies_to_drop -= 1
            raise TimeoutError

        if request.command is Command.SET_EXPOSURE:
            self.exposure_us = request.data
            return Reply(Status.OK)
        if request.command is Command.CAPTURE:
            return self._capture()

        return Reply(
            Status.OK,
            Telemetry(self.exposure_us, self.temperature_c, self._has_fault()),
        )

    def _capture(self) -> Reply:
        if self.temperature_c >= FAULT_TEMPERATURE_C:
            return Reply(Status.FAULT)

        image_data = [[0] * 540 for _ in range(540)]

        return Reply(Status.OK, Frame(image_data, self.exposure_us, BIT_DEPTH))

    def _has_fault(self) -> bool:
        return self.temperature_c >= FAULT_TEMPERATURE_C
