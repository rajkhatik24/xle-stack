#! /usr/bin/env bash

set -euo pipefail
if [[ "$EUID" -ne 0 ]]; then
	echo "ERROR: Run this script with sudo."
	exit 1
fi

echo "[INFO] Starting Xle host setup..."
# Resolve repository location
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(dirname "$SCRIPT_DIR")"
UDEV_DIR="$REPO_ROOT/config/udev"

echo "[INFO] Repository: $REPO_ROOT"
echo "[INFO] Udev configuration: $UDEV_DIR"


# Define required udev rule files
RULE_FILES=(
    "99-xle-cameras.rules"
    "99-xle-motors.rules"
)

# Validate configuration files
for rule in "${RULE_FILES[@]}"; do
    if [[ ! -f "$UDEV_DIR/$rule" ]]; then
        echo "[ERROR] Missing rule file: $rule"
        exit 1
    fi
done

echo "[INFO] Configuration files validated."


# Install udev rules
for rule in "${RULE_FILES[@]}"; do
    echo "[INFO] Installing $rule"
    install -m 644 "$UDEV_DIR/$rule" /etc/udev/rules.d/
done

echo "[INFO] Udev rules installed."


# Reload and apply udev rules
echo "[INFO] Reloading udev rules..."

udevadm control --reload-rules
udevadm trigger --subsystem-match=video4linux
udevadm trigger --subsystem-match=tty
udevadm settle

echo "[INFO] Udev rules applied."

# Expected hardware devices
DEVICES=(
    "/dev/xle/camera_head"
    "/dev/xle/camera_left_wrist"
    "/dev/xle/camera_right_wrist"
    "/dev/xle/motor_bus_1"
    "/dev/xle/motor_bus_2"
)

FAILED=0

echo "[INFO] Checking hardware devices..."

for device in "${DEVICES[@]}"; do
    if [[ -c "$device" ]]; then
        echo "[OK] $device -> $(readlink -f "$device")"
    else
        echo "[ERROR] Missing device: $device"
        FAILED=1
    fi
done

if [[ "$FAILED" -ne 0 ]]; then
    echo "[ERROR] Rules installed, but hardware validation failed."
    exit 1
fi

echo "[SUCCESS] XLe host setup completed."
