from isaacsim import SimulationApp

simulation_app = SimulationApp({
    "headless": False
})

import argparse
import numpy as np
import omni.usd
import omni.timeline
import carb

from environments.scenes import SCENES, get_scene_path
from environments.props import add_table
from xle_sim.robot import load_xle

from isaacsim.core.prims import SingleArticulation
from isaacsim.core.utils.types import ArticulationAction


ROBOT_PATH = "/World/XLeRobot"

# ---------------------------------------------------------
# XLE LEFT ARM DOF MAP
# ---------------------------------------------------------

DOF_MAP = {
    "Rotation": 3,
    "Pitch": 6,
    "Elbow": 9,
    "Wrist_Pitch": 11,
    "Wrist_Roll": 13,
    "Jaw": 15,
}

# Small step per key press
JOINT_STEP = 0.05
JAW_STEP = 0.02


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scene",
        choices=SCENES.keys(),
        default="grid",
    )

    args = parser.parse_args()

    # ---------------------------------------------------------
    # Load scene
    # ---------------------------------------------------------

    scene_path = get_scene_path(args.scene)

    print("\n==============================")
    print("XLE MANUAL JOINT CONTROL")
    print("==============================")
    print(f"Scene: {args.scene}")
    print(f"USD:   {scene_path}")

    omni.usd.get_context().open_stage(scene_path)

    for _ in range(100):
        simulation_app.update()

    stage = omni.usd.get_context().get_stage()

    if stage is None:
        raise RuntimeError("Failed to load scene.")

    # ---------------------------------------------------------
    # Load XLE
    # ---------------------------------------------------------

    robot_prim = load_xle(stage)

    print(f"XLe added at: {robot_prim.GetPath()}")

    if args.scene == "grid":
        add_table(stage)
        print("Manipulation table added.")

    for _ in range(100):
        simulation_app.update()

    # ---------------------------------------------------------
    # Create articulation
    # ---------------------------------------------------------

    print("\nCreating articulation...")

    robot = SingleArticulation(
        prim_path=ROBOT_PATH,
        name="xle"
    )

    timeline = omni.timeline.get_timeline_interface()
    timeline.play()

    for _ in range(60):
        simulation_app.update()

    robot.initialize()

    print("Articulation initialized.")

    # ---------------------------------------------------------
    # Print DOFs
    # ---------------------------------------------------------

    print("\n==============================")
    print("XLE DOFs")
    print("==============================")

    for i, name in enumerate(robot.dof_names):
        print(f"[{i:02d}] {name}")

    # ---------------------------------------------------------
    # Initial target pose
    # ---------------------------------------------------------

    current_positions = robot.get_joint_positions()

    target_positions = current_positions.copy()

    # ---------------------------------------------------------
    # Controls
    # ---------------------------------------------------------

    print("\n==============================")
    print("KEYBOARD CONTROLS")
    print("==============================")

    print("""
LEFT ARM

Q / A   Rotation       + / -
W / S   Pitch          + / -
E / D   Elbow          + / -
R / F   Wrist Pitch    + / -
T / G   Wrist Roll     + / -
Y / H   Jaw            + / -

SPACE   Print current joint positions
P       Reset left arm to zero pose
ESC     Exit
""")

    # ---------------------------------------------------------
    # Keyboard subscription
    # ---------------------------------------------------------

    input_interface = carb.input.acquire_input_interface()

    app_window = omni.appwindow.get_default_app_window()
    keyboard = app_window.get_keyboard()

    running = True

    def apply_joint_delta(joint_name, delta):

        index = DOF_MAP[joint_name]

        target_positions[index] += delta

        action = ArticulationAction(
            joint_positions=np.array(
                [target_positions[index]],
                dtype=np.float32
            ),
            joint_indices=np.array(
                [index],
                dtype=np.int32
            ),
        )

        robot.apply_action(action)

        print(
            f"{joint_name:<12} "
            f"target = {target_positions[index]: .3f} rad"
        )

    def reset_left_arm():

        print("\nResetting left arm...")

        indices = np.array(
            list(DOF_MAP.values()),
            dtype=np.int32
        )

        zeros = np.zeros(
            len(indices),
            dtype=np.float32
        )

        for idx in indices:
            target_positions[idx] = 0.0

        action = ArticulationAction(
            joint_positions=zeros,
            joint_indices=indices
        )

        robot.apply_action(action)

        print("Left arm reset target sent.")

    def keyboard_event(event):

        nonlocal running

        if event.type != carb.input.KeyboardEventType.KEY_PRESS:
            return True

        key = event.input.name

        # Rotation
        if key == "Q":
            apply_joint_delta("Rotation", +JOINT_STEP)

        elif key == "A":
            apply_joint_delta("Rotation", -JOINT_STEP)

        # Pitch
        elif key == "W":
            apply_joint_delta("Pitch", +JOINT_STEP)

        elif key == "S":
            apply_joint_delta("Pitch", -JOINT_STEP)

        # Elbow
        elif key == "E":
            apply_joint_delta("Elbow", +JOINT_STEP)

        elif key == "D":
            apply_joint_delta("Elbow", -JOINT_STEP)

        # Wrist Pitch
        elif key == "R":
            apply_joint_delta("Wrist_Pitch", +JOINT_STEP)

        elif key == "F":
            apply_joint_delta("Wrist_Pitch", -JOINT_STEP)

        # Wrist Roll
        elif key == "T":
            apply_joint_delta("Wrist_Roll", +JOINT_STEP)

        elif key == "G":
            apply_joint_delta("Wrist_Roll", -JOINT_STEP)

        # Jaw
        elif key == "Y":
            apply_joint_delta("Jaw", +JAW_STEP)

        elif key == "H":
            apply_joint_delta("Jaw", -JAW_STEP)

        # Print joints
        elif key == "SPACE":
            positions = robot.get_joint_positions()

            print("\nCurrent joint positions:")
            for i, name in enumerate(robot.dof_names):
                print(
                    f"[{i:02d}] "
                    f"{name:<20} "
                    f"{positions[i]: .4f}"
                )

        # Reset
        elif key == "P":
            reset_left_arm()

        # Exit
        elif key == "ESCAPE":
            running = False

        return True

    subscription = input_interface.subscribe_to_keyboard_events(
        keyboard,
        keyboard_event
    )

    # ---------------------------------------------------------
    # Simulation loop
    # ---------------------------------------------------------

    print("\nController ready.")
    print("Click inside the Isaac viewport, then use the keys above.\n")

    while simulation_app.is_running() and running:
        simulation_app.update()

    # ---------------------------------------------------------
    # Cleanup
    # ---------------------------------------------------------

    input_interface.unsubscribe_from_keyboard_events(
        keyboard,
        subscription
    )

    timeline.stop()


if __name__ == "__main__":

    try:
        main()

    finally:
        simulation_app.close()