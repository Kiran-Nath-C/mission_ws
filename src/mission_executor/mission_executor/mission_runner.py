import rclpy
from nav2_simple_commander.robot_navigator import BasicNavigator
from geometry_msgs.msg import PoseStamped

def make_pose(nav, x, y, yaw=0.0):
    p = PoseStamped()
    p.header.frame_id = 'map'
    p.header.stamp = nav.get_clock().now().to_msg()
    p.pose.position.x = x
    p.pose.position.y = y
    p.pose.orientation.w = 1.0
    return p

def execute_mission(nav, plan):
    """plan is a validated MissionPlan (from validator.py) — no LLM, no untrusted data past this point."""
    for i in range(plan.loop_count):
        poses = [make_pose(nav, wp.x, wp.y) for wp in plan.waypoints]
        nav.followWaypoints(poses)
        while not nav.isTaskComplete():
            pass
        print(f"loop {i+1}/{plan.loop_count} complete")

    home = make_pose(nav, 0.0, 0.0)
    nav.goToPose(home)
    while not nav.isTaskComplete():
        pass
    print("returned home, mission complete")


def main():
    rclpy.init()
    nav = BasicNavigator()
    nav.waitUntilNav2Active()

    from .validator import validate_plan
    from .llm_planner import get_mission_plan

    operator_prompt = input("Enter the action: ")
    raw = get_mission_plan(operator_prompt)
    print("Raw response from LLM:\n", raw)

    try:
        plan = validate_plan(raw)
        print("Final Plan for Executor:\n", plan)
    except ValueError as e:
        print(f"MISSION REJECTED — not sent to robot:\n{e}")
        rclpy.shutdown()
        return

    execute_mission(nav, plan)
    rclpy.shutdown()



if __name__ == '__main__':
    main()