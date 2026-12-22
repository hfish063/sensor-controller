from pathlib import Path

import pytest

from sensor_controller.client import SensorClient
from sensor_controller.ground.controller import SensorController
from sensor_controller.ground.models import Health
from sensor_controller.ground.store import ImageStore
from sensor_controller.links.mock import MockSensorLink


def build_controller(sensor: MockSensorLink, folder: Path) -> SensorController:
    return SensorController(SensorClient(sensor), ImageStore(folder))


def test_ground_can_set_exposure(tmp_path: Path) -> None:
    sensor = MockSensorLink()

    reply = build_controller(sensor, tmp_path).handle("set_exposure", 5000)

    assert reply.ok
    assert SensorClient(sensor).get_telemetry().exposure_us == 5000


def test_ground_can_capture_an_image(tmp_path: Path) -> None:
    controller = build_controller(MockSensorLink(), tmp_path)

    reply = controller.handle("capture")

    assert reply.ok
    assert reply.data.suffix == ".raw"
    assert reply.data.exists()


def test_failed_save_is_reported_to_ground(tmp_path: Path) -> None:
    invalid_folder = tmp_path / "images"
    invalid_folder.write_text("Incoming file...")

    reply = build_controller(MockSensorLink(), invalid_folder).handle("capture")

    assert not reply.ok
    assert reply.error != None


def test_sensor_fault_is_reported_to_the_ground(tmp_path: Path) -> None:
    sensor = MockSensorLink()
    sensor.temperature_c = 90.0

    reply = build_controller(sensor, tmp_path).handle("capture")

    assert not reply.ok
    assert reply.error != None


@pytest.mark.parametrize(
    ("command", "value"),
    [("launch", None), ("set_exposure", None), ("set_exposure", 0)],
)
def test_bad_command_is_refused(
    tmp_path: Path, command: str, value: int | None
) -> None:
    reply = build_controller(MockSensorLink(), tmp_path).handle(command, value)

    assert not reply.ok


@pytest.mark.parametrize(
    ("temperature_c", "expected"),
    [(35.0, Health.NOMINAL), (90.0, Health.FAULT)],
)
def test_health_reflects_the_temperature(
    tmp_path: Path, temperature_c: float, expected: Health
) -> None:
    sensor = MockSensorLink()
    sensor.temperature_c = temperature_c

    reply = build_controller(sensor, tmp_path).handle("health_check")

    assert reply.data.health is expected
    assert reply.data.telemetry.temperature_c == temperature_c


def test_health_is_reported_when_sensor_is_offline(tmp_path: Path) -> None:
    sensor = MockSensorLink()
    sensor.replies_to_drop = 3

    reply = build_controller(sensor, tmp_path).handle("health_check")

    assert reply.ok
    assert reply.data.health is Health.OFFLINE


def test_capture_returns_a_frame() -> None:
    client = SensorClient(MockSensorLink())
    client.set_exposure(5000)

    frame = client.capture()

    assert (frame.width, frame.height) == (540, 540)
    assert frame.exposure_us == 5000
    assert frame.bit_depth == 12
