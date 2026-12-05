# XLe Stack — Agent Guide

## Project Goal

Develop a modular robotics software stack for XLeRobot, supporting physical hardware, simulation, perception, manipulation, navigation, teleoperation and learned policies.

The project serves as both a functional robotics platform and a hands-on learning environment for production robotics software engineering.

## System Architecture

### Development Workstation — G14

- Windows 11 and WSL2
- VS Code Remote SSH
- Windows Terminal with Terminator-style shortcuts
- NVIDIA Isaac Sim for simulation and experimentation

### Robot Compute — M16

- Ubuntu 22.04 LTS
- NVIDIA RTX 3050, 4 GB VRAM
- Docker Engine and Docker Compose
- Tailscale SSH
- tmux for operations and diagnostics
- Repository: `~/Projects/xle`

### Robotics Runtime

- Ubuntu 24.04 container environment
- ROS 2 Jazzy
- Python 3.12
- Docker-based dependency isolation

Keep robotics application dependencies inside containers wherever practical.

## Repository Organization

The intended repository structure is:

```
xle-stack/
├── assets/
├── docker/
├── ros2_ws/
│   └── src/
│       ├── bringup/
│       ├── robot_description/
│       ├── sensors/
│       ├── hardware/
│       ├── manipulation/
│       ├── perception/
│       ├── navigation/
│       └── teleop/
├── config/
├── simulation/
├── scripts/
├── tests/
├── docs/
├── compose.yaml
├── AGENTS.md
├── README.md
├── .gitignore
└── .dockerignore
```

This is a target structure. Introduce directories and packages only when required.

## Architectural Principles

- Git manages source code and configuration.
- Docker manages execution environments.
- Docker Compose manages container lifecycle.
- ROS 2 manages robotics communication.
- ROS 2 Launch manages node bringup.
- tmux provides an operations and debugging interface.

Dockerfiles belong under `docker/`. Robotics application code belongs in the ROS 2 workspace.

Do not assume that every ROS 2 package requires its own container.

Use bind mounts during development and versioned, self-contained images for deployment.

Prefer established robotics libraries and interfaces over unnecessary custom implementations.

## Git Workflow

- `main`: Stable and validated software.
- `develop`: Integration and testing.
- `feat/*`: Feature development.
- `fix/*`: Bug fixes.
- `archive/*`: Preserved historical implementations.

Create small, meaningful commits. Review changes before committing. Merge features into `develop` through pull requests and promote validated changes to `main`.

Do not rewrite shared branch history or force-push without explicit approval.

## Development Rules

1. Keep implementations small, modular and testable.
2. Explain architectural decisions before introducing new technologies.
3. Avoid unnecessary dependencies and infrastructure.
4. Separate hardware interfaces from high-level robot logic.
5. Keep robot-specific parameters outside application code.
6. Use structured logging and explicit error handling.
7. Validate hardware access before enabling actuation.
8. Implement appropriate motor limits, watchdogs and emergency-stop mechanisms.
9. Avoid privileged containers and unnecessary network exposure.
10. Never commit credentials, private keys, generated build files or runtime logs.
11. Preserve compatibility between simulated and physical robot interfaces where practical.
12. Do not introduce new components before their prerequisites are validated.

## Startup and Operations

The eventual robotics stack should support a unified startup command.

Docker Compose and ROS 2 Launch should manage runtime processes independently of interactive terminal sessions.

The startup utility should create a dedicated tmux operations dashboard containing:

- One pane displaying startup progress and system logs.
- Three interactive panes for diagnostics and debugging.

The robotics stack must not depend on an active SSH or tmux client to remain operational.

## Legacy Implementation

The original simulation-first manipulation implementation is preserved in:

`archive/legacy-manipulation`

Previous simulation and hardware-control feature branches are also retained.

Reuse validated legacy functionality selectively instead of duplicating working implementations.

## Development Roadmap

- M1 — Repository and runtime foundation
- M2 — Camera and sensor bringup
- M3 — Robot description and coordinate transforms
- M4 — Arm hardware interface
- M5 — Mobile base interface
- M6 — Unified startup and diagnostics
- M7 — Teleoperation
- M8 — Perception
- M9 — SLAM and navigation
- M10 — Manipulation and motion planning
- M11 — Demonstration recording and replay
- M12 — Learned policies and sim-to-real integration
- M13 — Automated testing, releases and deployment

Implement and validate each milestone incrementally.