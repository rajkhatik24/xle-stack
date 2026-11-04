from isaacsim import SimulationApp

simulation_app = SimulationApp({
    "headless": False
})

import argparse
import numpy as np
import omni.usd
import omni.timeline

from environments.scenes import SCENES, get_scene_path
from xle_sim.robot import load_xle

from isaacsim.core.prims import SingleArticulation
from isaacsim.core.utils.types import ArticulationAction


ROBOT_PATH = "/World/XLeRobot"
TEST_DOF_INDEX = 9   # Elbow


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
    print("XLE JOINT CONTROL TEST")
    print("==============================")
    print(f"Scene: {args.scene}")
    print(f"USD:   {scene_path}")

    omni.usd.get_context().open_stage(scene_path)

    # Let scene load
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

    # IMPORTANT:
    # No table for this test.
    #
    # We are isolating robot articulation/control only.

    # Let robot USD reference resolve
    for _ in range(100):
        simulation_app.update()

    # ---------------------------------------------------------
    # Create articulation
    # ---------------------------------------------------------

    print("\nCreating SingleArticulation...")

    robot = SingleArticulation(
        prim_path=ROBOT_PATH,
        name="xle"
    )

    # ---------------------------------------------------------
    # Start physics
    # ---------------------------------------------------------

    timeline = omni.timeline.get_timeline_interface()

    timeline.play()

    print("Timeline started.")

    # Give PhysX time to initialize
    for _ in range(60):
        simulation_app.update()

    # ---------------------------------------------------------
    # Initialize articulation
    # ---------------------------------------------------------

    print("Initializing articulation...")

    robot.initialize()

    print("Articulation initialized.")

    # ---------------------------------------------------------
    # Print DOFs
    # ---------------------------------------------------------

    print("\n==============================")
    print("XLE DOFs")
    print("==============================")

    dof_names = robot.dof_names

    print(f"\nNumber of DOFs: {len(dof_names)}\n")

    for i, name in enumerate(dof_names):
        print(f"[{i:02d}] {name}")

    # ---------------------------------------------------------
    # Read current joint positions
    # ---------------------------------------------------------

    current_positions = robot.get_joint_positions()

    print("\nCurrent joint positions:")
    print(current_positions)

    print("\nPosition array shape:")
    print(current_positions.shape)

    # ---------------------------------------------------------
    # Pick elbow
    # ---------------------------------------------------------

    joint_name = dof_names[TEST_DOF_INDEX]

    start_position = float(
        current_positions[TEST_DOF_INDEX]
    )

    delta = 0.15

    target_position = start_position + delta

    print("\n==============================")
    print("SINGLE JOINT TEST")
    print("==============================")

    print(f"Testing DOF index: {TEST_DOF_INDEX}")
    print(f"Joint name:        {joint_name}")

    print(
        f"Starting position: {start_position:.6f} rad"
    )

    print(
        f"Target position:   {target_position:.6f} rad"
    )

    # ---------------------------------------------------------
    # Construct action
    # ---------------------------------------------------------

    action = ArticulationAction(
        joint_positions=np.array(
            [target_position],
            dtype=np.float32
        ),
        joint_indices=np.array(
            [TEST_DOF_INDEX],
            dtype=np.int32
        ),
    )

    # ---------------------------------------------------------
    # Apply action
    # ---------------------------------------------------------

    print("\nSending position target...")

    try:

        robot.apply_action(action)

        print("Command accepted.")

    except Exception as exc:

        print("\n==============================")
        print("APPLY ACTION FAILED")
        print("==============================")

        print(repr(exc))

        raise

    # ---------------------------------------------------------
    # Run simulation
    # ---------------------------------------------------------

    print("\nRunning simulation...")

    for _ in range(300):
        simulation_app.update()

    # ---------------------------------------------------------
    # Read final position
    # ---------------------------------------------------------

    final_positions = robot.get_joint_positions()

    final_position = float(
        final_positions[TEST_DOF_INDEX]
    )

    error = abs(
        target_position - final_position
    )

    # ---------------------------------------------------------
    # Print results
    # ---------------------------------------------------------

    print("\n==============================")
    print("RESULT")
    print("==============================")

    print(f"Joint:     {joint_name}")
    print(f"Start:     {start_position:.6f} rad")
    print(f"Commanded: {target_position:.6f} rad")
    print(f"Actual:    {final_position:.6f} rad")
    print(f"Error:     {error:.6f} rad")

    # ---------------------------------------------------------
    # Keep Isaac open
    # ---------------------------------------------------------

    print("\nTest complete.")
    print("Close Isaac Sim to exit.")

    while simulation_app.is_running():
        simulation_app.update()


if __name__ == "__main__":

    try:
        main()

    except Exception as exc:

        print("\n==============================")
        print("SCRIPT FAILED")
        print("==============================")

        print(repr(exc))

        raise

    finally:

        simulation_app.close()