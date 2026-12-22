class SensorError(Exception):
    pass


class SensorFaultError(SensorError):
    pass


class CommunicationError(SensorError):
    pass


class InvalidCommandError(SensorError):
    pass


class StorageError(SensorError):
    pass
