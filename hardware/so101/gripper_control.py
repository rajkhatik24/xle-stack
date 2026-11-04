
import time
from lerobot.robots.so_follower import (
    SO101Follower,
    SO101FollowerConfig,
)

PORT = "/dev/ttyACM0"
ARM_ID = "my_arm"

# Physically tested range so far
CLOSED = 0.0
OPEN = 43.0

STEP = 4.0
SETTLE_TIME = 0.4
MIN_PROGRESS = 0.6

robot = SO101Follower(
    SO101FollowerConfig(
        port=PORT,
        id=ARM_ID,
        disable_torque_on_disconnect=True,
    )
)


def position():
    return float(robot.get_observation()["gripper.pos"])


def move_gripper(target, stop_on_stall=True):
    current = position()
    direction = 1 if target > current else -1
    stalled = 0

    while abs(target - current) > 1.0:
        next_target = current + direction * min(
            STEP, abs(target - current)
        )

        robot.send_action({"gripper.pos": next_target})
        time.sleep(SETTLE_TIME)

        new_position = position()
        progress = (new_position - current) * direction

        print(f"Position: {new_position:.1f}")

        if progress < MIN_PROGRESS:
            stalled += 1
        else:
            stalled = 0

        if stop_on_stall and stalled >= 2:
            print("Movement stalled — stopping commands.")
            print("Possible object contact or obstruction.")
            break

        current = new_position

    print("Finished.\n")


try:
    robot.connect(calibrate=False)

    print("O = Open")
    print("C = Close")
    print("G = Grasp (experimental)")
    print("Q = Quit")

    while True:
        cmd = input("\nCommand: ").strip().lower()

        if cmd == "q":
            break
        elif cmd == "o":
            move_gripper(OPEN)
        elif cmd == "c":
            move_gripper(CLOSED)
        elif cmd == "g":
            print("Experimental grasp detection enabled.")
            move_gripper(CLOSED, stop_on_stall=True)

finally:
    if robot.is_connected:
        robot.disconnect()
