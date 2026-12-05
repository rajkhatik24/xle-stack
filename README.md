# XLe Stack

A modular robotics software stack for XLeRobot, built around ROS 2, Docker and reproducible development workflows.

## Overview

The project explores the development of a complete mobile manipulation platform, covering hardware integration, sensing, perception, navigation, teleoperation and learned manipulation policies.

## Technology Stack

- ROS 2 Jazzy
- Docker and Docker Compose
- Python and C++
- NVIDIA CUDA
- NVIDIA Isaac Sim
- Tailscale
- Git and GitHub

## Architecture

The repository follows a modular monorepo architecture, separating robotics application code, runtime environments, robot configurations, simulation and deployment utilities.

## Development Status

Currently establishing the core software architecture and containerized robotics runtime.

## Development Workflow

Feature development takes place on dedicated feature branches, with integration into `develop` and validated releases promoted to `main`.

## Roadmap

- [ ] Containerized ROS 2 runtime
- [ ] Camera and sensor integration
- [ ] Robot description and transforms
- [ ] Arm and mobile base control
- [ ] Automated stack bringup
- [ ] Teleoperation
- [ ] Perception
- [ ] SLAM and navigation
- [ ] Manipulation
- [ ] Learning-based control
- [ ] Automated testing and deployment