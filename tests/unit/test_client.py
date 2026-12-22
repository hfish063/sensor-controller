import pytest

from sensor_controller.client import SensorClient
from sensor_controller.errors import CommunicationError
from sensor_controller.links.mock import MockSensorLink


def test_exposure_is_reported() -> None:
    client = SensorClient(MockSensorLink())
    client.set_exposure(5000)

    assert client.get_telemetry().exposure_us == 5000


def test_capture_returns_rows_of_pixels() -> None:
    frame = SensorClient(MockSensorLink()).capture()
    image = frame.pixels

    assert len(image) != 0
    assert all(len(row) != 0 for row in image)


def test_command_is_retried_after_a_lost_reply() -> None:
    sensor = MockSensorLink()
    sensor.replies_to_drop = 2

    assert SensorClient(sensor).get_telemetry().temperature_c == 35.0


def test_client_gives_up_after_three_attempts() -> None:
    sensor = MockSensorLink()
    sensor.replies_to_drop = 3

    with pytest.raises(CommunicationError):
        SensorClient(sensor).get_telemetry()
