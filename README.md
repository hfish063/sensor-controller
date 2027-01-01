# Sensor Controller

## About

### Introduction

A basic controller for a generic monochrome imaging sensor, written in Python.

There is no real hardware, so a simulated sensor stands in for the firmware. The program layers exchange plain Python objects to keep the design simple. In actuality, a real link would need this data converted to bytes, with appropriate checksums for verification.

### Design Decisions

- SensorLink is an interface, so real hardware can replace the mock without changing the controller.
- Ground commands and sensor commands are separate, so each can change independently.
- Lost replies are retried up to 3 times, then reported as a communication error.
- Images are saved as raw bytes plus a `.json` file to store metadata.

## Prerequisites

- [Git](https://git-scm.com/downloads), to clone the repository
- [uv](https://docs.astral.sh/uv/getting-started/installation/), to install dependencies and run the program
- Python 3.15 or newer. If it is not installed, uv downloads it automatically

No sensor hardware is needed, as the program uses a simulated sensor.

## Usage

### Running the Program

From the project folder:

```sh
uv sync
uv run sensor-controller
```

To simulate lost replies from the sensor:

```sh
uv run sensor-controller --drop-replies 2
```

Each command is attempted up to 3 times, so dropping 3 or more replies makes the sensor appear offline.

### Commands

| Command             | Description                                            |
| ------------------- | ------------------------------------------------------ |
| `set_exposure <us>` | Set the exposure time, from 10 to 1000000 microseconds |
| `capture`           | Capture an image and save it to `captures/`            |
| `health_check`      | Show the sensor's health and telemetry                 |
| `quit`              | Exit the program                                       |

Each image is saved as a `.raw` file, with its details in a matching `.json` file.

### Running the Tests

```sh
uv run pytest
```
