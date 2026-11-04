import time
from lerobot.robots.so_follower import SO101Follower, SO101FollowerConfig

robot = SO101Follower(
    SO101FollowerConfig(
        port="/dev/ttyACM0",
        id="my_arm",
        disable_torque_on_disconnect=True,
    )
)

try:
    robot.connect(calibrate=False)
    print("Reading gripper position. Ctrl+C to stop.")

    while True:
        obs = robot.get_observation()
        print(
            f"\rGripper: {obs['gripper.pos']:.2f}",
            end="",
            flush=True,
        )
        time.sleep(0.2)

except KeyboardInterrupt:
    print("\nStopped.")

finally:
    if robot.is_connected:
        robot.disconnect()