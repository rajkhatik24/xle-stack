from isaacsim import SimulationApp

simulation_app = SimulationApp({
    "headless": False
})

import argparse
import omni.usd

from pxr import UsdPhysics

from environments.scenes import SCENES, get_scene_path
from environments.props import add_table
from xle_sim.robot import load_xle


def inspect_robot(stage, robot_path="/World/XLeRobot"):

    print("\n")
    print("=" * 70)
    print("XLE ARTICULATION INSPECTION")
    print("=" * 70)

    robot_prim = stage.GetPrimAtPath(robot_path)

    if not robot_prim.IsValid():
        print(f"ERROR: Robot not found at {robot_path}")
        return

    print(f"\nRobot root found:")
    print(f"  {robot_path}")
    print(f"  Type: {robot_prim.GetTypeName()}")

    articulation_roots = []
    joints = []

    # ---------------------------------------------------------
    # Walk through everything below XLeRobot
    # ---------------------------------------------------------

    for prim in stage.Traverse():

        path = str(prim.GetPath())

        if not path.startswith(robot_path):
            continue

        # -----------------------------------------------------
        # Check ArticulationRootAPI
        # -----------------------------------------------------

        if prim.HasAPI(UsdPhysics.ArticulationRootAPI):

            articulation_roots.append(path)

        # -----------------------------------------------------
        # Check Physics Joints
        # -----------------------------------------------------

        if prim.IsA(UsdPhysics.Joint):

            joints.append(prim)

    # ---------------------------------------------------------
    # Print articulation roots
    # ---------------------------------------------------------

    print("\n")
    print("-" * 70)
    print("ARTICULATION ROOTS")
    print("-" * 70)

    if articulation_roots:

        for root in articulation_roots:
            print(f"  FOUND: {root}")

    else:

        print("  NONE FOUND")

    # ---------------------------------------------------------
    # Print all joints
    # ---------------------------------------------------------

    print("\n")
    print("-" * 70)
    print("PHYSICS JOINTS")
    print("-" * 70)

    if not joints:

        print("  No physics joints found.")

    else:

        print(f"\nTotal physics joints: {len(joints)}\n")

        for i, prim in enumerate(joints):

            path = str(prim.GetPath())
            joint = UsdPhysics.Joint(prim)

            print(f"[{i:02d}] {path}")
            print(f"     Type: {prim.GetTypeName()}")

            # Body connections
            body0 = joint.GetBody0Rel().GetTargets()
            body1 = joint.GetBody1Rel().GetTargets()

            print(f"     Body0: {body0}")
            print(f"     Body1: {body1}")

            # -------------------------------------------------
            # Revolute joint information
            # -------------------------------------------------

            if prim.IsA(UsdPhysics.RevoluteJoint):

                rev = UsdPhysics.RevoluteJoint(prim)

                axis = rev.GetAxisAttr().Get()
                lower = rev.GetLowerLimitAttr().Get()
                upper = rev.GetUpperLimitAttr().Get()

                print("     Joint type: REVOLUTE")
                print(f"     Axis:        {axis}")
                print(f"     Lower limit: {lower}")
                print(f"     Upper limit: {upper}")

            # -------------------------------------------------
            # Prismatic joint information
            # -------------------------------------------------

            elif prim.IsA(UsdPhysics.PrismaticJoint):

                prism = UsdPhysics.PrismaticJoint(prim)

                axis = prism.GetAxisAttr().Get()
                lower = prism.GetLowerLimitAttr().Get()
                upper = prism.GetUpperLimitAttr().Get()

                print("     Joint type: PRISMATIC")
                print(f"     Axis:        {axis}")
                print(f"     Lower limit: {lower}")
                print(f"     Upper limit: {upper}")

            # -------------------------------------------------
            # Fixed joint
            # -------------------------------------------------

            elif prim.IsA(UsdPhysics.FixedJoint):

                print("     Joint type: FIXED")

            else:

                print("     Joint type: OTHER")

            # -------------------------------------------------
            # Check joint drives
            # -------------------------------------------------

            drive_found = False

            for drive_name in ["angular", "linear"]:

                drive = UsdPhysics.DriveAPI.Get(
                    prim,
                    drive_name
                )

                if drive:

                    stiffness = drive.GetStiffnessAttr().Get()
                    damping = drive.GetDampingAttr().Get()
                    max_force = drive.GetMaxForceAttr().Get()

                    target_position = (
                        drive.GetTargetPositionAttr().Get()
                    )

                    target_velocity = (
                        drive.GetTargetVelocityAttr().Get()
                    )

                    print(f"     Drive: {drive_name}")
                    print(f"       stiffness:      {stiffness}")
                    print(f"       damping:        {damping}")
                    print(f"       max force:      {max_force}")
                    print(f"       target pos:     {target_position}")
                    print(f"       target velocity:{target_velocity}")

                    drive_found = True

            if not drive_found:
                print("     Drive: NONE")

            print()

    # ---------------------------------------------------------
    # Summary
    # ---------------------------------------------------------

    print("\n")
    print("=" * 70)
    print("SUMMARY")
    print("=" * 70)

    print(f"Robot path:         {robot_path}")
    print(f"Articulation roots: {len(articulation_roots)}")
    print(f"Physics joints:     {len(joints)}")

    if len(articulation_roots) == 0:

        print("\nWARNING:")
        print("No ArticulationRootAPI was found.")
        print("The robot may not currently be configured as an articulation.")

    elif len(articulation_roots) == 1:

        print("\nGOOD:")
        print("Exactly one articulation root was found.")

    else:

        print("\nWARNING:")
        print("Multiple articulation roots were found.")
        print("We need to inspect whether that is intentional.")

    print("=" * 70)


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--scene",
        choices=SCENES.keys(),
        default="simple_room",
    )

    args = parser.parse_args()

    # ---------------------------------------------------------
    # Load environment
    # ---------------------------------------------------------

    scene_path = get_scene_path(args.scene)

    print("\n==============================")
    print("SCENE TEST")
    print("==============================")

    print(f"Scene: {args.scene}")
    print(f"USD:   {scene_path}")

    omni.usd.get_context().open_stage(scene_path)

    # Let environment load
    for _ in range(100):
        simulation_app.update()

    stage = omni.usd.get_context().get_stage()

    if stage is None:
        raise RuntimeError("Failed to load scene.")

    # ---------------------------------------------------------
    # Load XLE
    # ---------------------------------------------------------

    robot = load_xle(stage)

    print(f"XLe added at: {robot.GetPath()}")

    # ---------------------------------------------------------
    # Add manipulation table
    # ---------------------------------------------------------

    if args.scene == "grid":

        add_table(stage)

        print("Manipulation table added.")

    # Let referenced robot USD resolve
    for _ in range(100):
        simulation_app.update()

    print("Scene loaded.")

    # ---------------------------------------------------------
    # Inspect XLE
    # ---------------------------------------------------------

    inspect_robot(
        stage,
        robot_path=str(robot.GetPath())
    )

    # ---------------------------------------------------------
    # Keep Isaac open
    # ---------------------------------------------------------

    print("\nClose Isaac Sim to exit.\n")

    while simulation_app.is_running():
        simulation_app.update()


if __name__ == "__main__":

    try:
        main()

    finally:
        simulation_app.close()