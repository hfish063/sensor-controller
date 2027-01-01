import argparse
import logging
from collections.abc import Sequence
from pathlib import Path

from sensor_controller.client import SensorClient
from sensor_controller.ground.controller import SensorController
from sensor_controller.ground.models import GroundReply, SensorHealth
from sensor_controller.ground.store import ImageStore
from sensor_controller.links.mock import MockSensorLink

CAPTURES_FOLDER = Path("captures")


def non_negative_int(text: str) -> int:
    value = int(text)

    if value < 0:
        raise argparse.ArgumentTypeError("Must be 0 or greater")

    return value


def parse_args(argv: Sequence[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="sensor-controller",
        description="Control a simulated generic imaging sensor.",
    )
    parser.add_argument(
        "--drop-replies",
        type=non_negative_int,
        default=0,
        metavar="N",
        help="drop the sensor's first N replies, to demo retries (default: 0)",
    )

    return parser.parse_args(argv)


def format_reply(reply: GroundReply) -> str:
    if not reply.ok:
        return f"Error: {reply.error}"

    match reply.data:
        case int() as exposure_us:
            return f"Exposure set to {exposure_us} us"
        case Path() as path:
            return f"Image saved to {path}"
        case SensorHealth(health=health, telemetry=None):
            return f"Health: {health.value}"
        case SensorHealth(health=health, telemetry=telemetry):
            return (
                f"Health: {health.value}, "
                f"{telemetry.temperature_c} C, "
                f"exposure {telemetry.exposure_us} us"
            )
        case _:
            return str(reply.data)


def run(controller: SensorController) -> None:
    print("Commands: set_exposure <us>, capture, health_check, quit")

    while True:
        try:
            words = input("ground> ").split()
        except EOFError, KeyboardInterrupt:
            break

        if not words:
            continue
        if words[0] == "quit":
            break

        try:
            value = int(words[1]) if len(words) > 1 else None
        except ValueError:
            print("Error: value must be a whole number")
            continue

        reply = controller.handle(words[0], value)
        print(format_reply(reply))


def main() -> None:
    logging.basicConfig(filename="sensor.log", level=logging.INFO)

    args = parse_args()

    link = MockSensorLink(replies_to_drop=args.drop_replies)
    client = SensorClient(link)

    controller = SensorController(client, ImageStore(CAPTURES_FOLDER))

    run(controller)
