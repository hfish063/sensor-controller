import pytest

from sensor_controller.main import parse_args


def test_no_replies_are_dropped_by_default() -> None:
    assert parse_args([]).drop_replies == 0


def test_drop_replies_is_parsed() -> None:
    assert parse_args(["--drop-replies", "2"]).drop_replies == 2


@pytest.mark.parametrize("value", ["-1", "abc"])
def test_invalid_drop_replies_is_rejected(value: str) -> None:
    with pytest.raises(SystemExit):
        parse_args(["--drop-replies", value])
