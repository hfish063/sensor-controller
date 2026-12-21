# Sensor Controller

## About

### Introduction

A basic controller for a generic monochrome imaging sensor, written in Python.

There is no real hardware, so a simulated sensor stands in for the firmware. The program layers exchange plain Python objects to keep the design simple. In actuality, a real link would need this data converted to bytes, with appropriate checksums for verification.

### Program Flow

The program supports the following

```mermaid
flowchart LR
    A["Ground (User)"] -->|User commands| B["Sensor Controller"]
    B -->|Sensor commands| C["Sensor & Firmware"]

    C -->|Telemetry| B
    B -->|State of health| A
```
