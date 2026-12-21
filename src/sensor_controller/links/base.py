from abc import ABC, abstractmethod

from sensor_controller.protocol.messages import Reply, Request


class SensorLink(ABC):
    @abstractmethod
    def send(self, request: Request) -> Reply:
        """Send one request and return the reply. Raises TimeoutError if none arrives."""
        ...
