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

def main():
    rclpy.init()
    nav = BasicNavigator()
    nav.waitUntilNav2Active()

    waypoints = [(1.0, 0.0), (1.0, 1.0), (0.0, 1.0), (0.0, 0.0)]  # a square loop
    loop_count = 2

    for i in range(loop_count):
        poses = [make_pose(nav, x, y) for x, y in waypoints]
        nav.followWaypoints(poses)
        while not nav.isTaskComplete():
            pass
        print(f"loop {i+1}/{loop_count} complete")

    rclpy.shutdown()

if __name__ == '__main__':
    main()
