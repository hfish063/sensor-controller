from pathlib import Path

from sensor_controller.client import SensorClient
from sensor_controller.ground.controller import SensorController
from sensor_controller.ground.store import ImageStore
from sensor_controller.links.mock import MockSensorLink

CAPTURES_FOLDER = Path("captures")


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
        print(reply.data if reply.ok else f"Error: {reply.error}")


def main() -> None:
    client = SensorClient(MockSensorLink())
    controller = SensorController(client, ImageStore(CAPTURES_FOLDER))
    run(controller)
