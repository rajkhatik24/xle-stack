
from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig
import time
robot = SO101Follower(
    SO101FollowerConfig(
        port="/dev/ttyACM0",
        id="my_arm",
        max_relative_target=2.0,
        disable_torque_on_disconnect=True,
    )
)

try:
    # Use existing calibration, do not recalibrate
    robot.connect(calibrate=False)

    # Read actual gripper position (0–100)
    observation = robot.get_observation()
    current = float(observation["gripper.pos"])
    print(f"Current gripper position: {current:.2f}")

    if not 0 <= current <= 100:
        raise ValueError("Unexpected gripper position. Aborting.")

    # Move 2 units toward the middle of the range
    delta = 2.0 if current < 50 else -2.0
    target = current + delta

    print(f"Proposed movement: {current:.2f} -> {target:.2f}")
    confirmation = input("Move gripper? Type YES: ")

    if confirmation == "YES":
#        robot.send_action({"gripper.pos": target})
#        print("Command sent!")
#        print("New position:", robot.get_observation()["gripper.pos"])
        actual_action = robot.send_action({"gripper.pos": target})
        print("Actual command:", actual_action)

        time.sleep(1.5)

        new_position = robot.get_observation()["gripper.pos"]
        print(f"Before: {current:.2f}")
        print(f"Target: {target:.2f}")
        print(f"After:  {new_position:.2f}")
        print(f"Change: {new_position - current:.2f}")

    else:
        print("Movement cancelled.")

finally:
    if robot.is_connected:
        robot.disconnect()
