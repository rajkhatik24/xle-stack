
"""Read-only Feetech servo discovery for SO-101."""

import scservo_sdk as scs

PORT = "/dev/ttyACM0"
BAUDRATE = 1_000_000
MOTOR_IDS = range(1, 7)


def main():
    port = scs.PortHandler(PORT)
    packet = scs.PacketHandler(0)

    if not port.openPort():
        raise RuntimeError(f"Cannot open {PORT}")

    try:
        if not port.setBaudRate(BAUDRATE):
            raise RuntimeError("Cannot set baud rate")

        for motor_id in MOTOR_IDS:
            model, result, error = packet.ping(port, motor_id)

            if result == scs.COMM_SUCCESS and error == 0:
                print(f"Motor {motor_id}: OK (model {model})")
            else:
                print(
                    f"Motor {motor_id}: No valid response "
                    f"(result={result}, error={error})"
                )
    finally:
        port.closePort()


if __name__ == "__main__":
    main()
