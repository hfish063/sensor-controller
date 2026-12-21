import logging
from typing import Any, assert_never

from sensor_controller.client import SensorClient
from sensor_controller.errors import (
    CommunicationError,
    InvalidCommandError,
    SensorError,
)
from sensor_controller.ground.commands import GroundCommand
from sensor_controller.ground.models import GroundReply, Health, SensorHealth

logger = logging.getLogger(__name__)

MIN_EXPOSURE_US = 10
MAX_EXPOSURE_US = 1000000


class SensorController:
    """Runs ground commands on the sensor."""

    def __init__(self, client: SensorClient) -> None:
        self._client = client

    def handle(self, command: str, value: int | None = None) -> GroundReply:
        logger.info("Command: %s %s", command, value)

        try:
            data = self._run(self._parse(command), value)
        except SensorError as error:
            logger.error("%s failed: %s", command, error)
            return GroundReply(ok=False, error=str(error))

        return GroundReply(ok=True, data=data)

    def _parse(self, command: str) -> GroundCommand:
        """Turns the incoming string into a GroundCommand."""
        try:
            return GroundCommand(command)
        except ValueError:
            raise InvalidCommandError(f"Unknown command: {command}") from None

    def _run(self, command: GroundCommand, value: int | None) -> Any:
        match command:
            case GroundCommand.SET_EXPOSURE:
                return self._set_exposure(value)
            case GroundCommand.CAPTURE:
                return self._client.capture()
            case GroundCommand.HEALTH_CHECK:
                return self._health_check()
            case _:
                assert_never(command)

    def _set_exposure(self, value: int | None) -> None:
        if value is None or not MIN_EXPOSURE_US <= value <= MAX_EXPOSURE_US:
            raise InvalidCommandError(
                f"Exposure must be {MIN_EXPOSURE_US}-{MAX_EXPOSURE_US} us"
            )

        self._client.set_exposure(value)

    def _health_check(self) -> SensorHealth:
        try:
            telemetry = self._client.get_telemetry()
        except CommunicationError:
            return SensorHealth(Health.OFFLINE)

        if telemetry.has_fault:
            health = Health.FAULT
        else:
            health = Health.NOMINAL

        return SensorHealth(health, telemetry)
