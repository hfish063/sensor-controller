# Sensor Controller

## About

### Introduction

A basic controller for a generic monochrome imaging sensor, written in Python.

There is no real hardware, so a simulated sensor stands in for the firmware. The program layers exchange plain Python objects to keep the design simple. In actuality, a real link would need this data converted to bytes, with appropriate checksums for verification.

### Program Flow

The program supports the following

```mermaid
flowchart LR
    A["Ground (User)"] --> B["Sensor Controller"]
    B --> C["Sensor & Firmware"]

    C --> B
    B --> A
```

## Prerequisites

- [Git](https://git-scm.com/downloads), to clone the repository
- [uv](https://docs.astral.sh/uv/getting-started/installation/), to install dependencies and run the program
- Python 3.15 or newer. If it is not installed, uv downloads it automatically

No sensor hardware is needed, as the program uses a simulated sensor.
