import pytest

from sensor_controller.client import SensorClient
from sensor_controller.ground.controller import SensorController
from sensor_controller.ground.models import Health
from sensor_controller.links.mock import MockSensorLink


def build_controller(sensor: MockSensorLink) -> SensorController:
    return SensorController(SensorClient(sensor))


def test_ground_can_set_exposure() -> None:
    sensor = MockSensorLink()

    reply = build_controller(sensor).handle("set_exposure", 5000)

    assert reply.ok
    assert SensorClient(sensor).get_telemetry().exposure_us == 5000


def test_ground_can_capture_an_image() -> None:
    controller = build_controller(MockSensorLink())

    reply = controller.handle("capture")

    assert reply.ok
    assert len(reply.data.pixels) != 0


def test_sensor_fault_is_reported_to_the_ground() -> None:
    sensor = MockSensorLink()
    sensor.temperature_c = 90.0

    reply = build_controller(sensor).handle("capture")

    assert not reply.ok
    assert reply.error != None


@pytest.mark.parametrize(
    ("command", "value"),
    [("launch", None), ("set_exposure", None), ("set_exposure", 0)],
)
def test_bad_command_is_refused(command: str, value: int | None) -> None:
    reply = build_controller(MockSensorLink()).handle(command, value)

    assert not reply.ok


@pytest.mark.parametrize(
    ("temperature_c", "expected"),
    [(35.0, Health.NOMINAL), (90.0, Health.FAULT)],
)
def test_health_reflects_the_temperature(
    temperature_c: float, expected: Health
) -> None:
    sensor = MockSensorLink()
    sensor.temperature_c = temperature_c

    reply = build_controller(sensor).handle("health_check")

    assert reply.data.health is expected
    assert reply.data.telemetry.temperature_c == temperature_c


def test_health_is_reported_when_sensor_is_offline() -> None:
    sensor = MockSensorLink()
    sensor.replies_to_drop = 3

    reply = build_controller(sensor).handle("health_check")

    assert reply.ok
    assert reply.data.health is Health.OFFLINE


def test_capture_returns_a_frame() -> None:
    client = SensorClient(MockSensorLink())
    client.set_exposure(5000)

    frame = client.capture()

    assert (frame.width, frame.height) == (540, 540)
    assert frame.exposure_us == 5000
    assert frame.bit_depth == 12
