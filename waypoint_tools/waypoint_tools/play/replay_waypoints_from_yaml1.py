import rclpy
from rclpy.node import Node
from rclpy.action import ActionClient
from nav2_msgs.action import NavigateThroughPoses
from geometry_msgs.msg import PoseStamped
import yaml
import time

class WaypointReplayer(Node):
    def __init__(self):
        super().__init__('waypoint_replayer')
        self.client = ActionClient(self, NavigateThroughPoses, '/navigate_through_poses')

        self.get_logger().info("⏳ Waiting for action server '/navigate_through_poses'...")
        self.client.wait_for_server()
        self.get_logger().info("✅ Action server available!")

        self.send_goal_from_yaml('/home/agilex/rviz_waypoints.yaml')

    def send_goal_from_yaml(self, filepath):
        with open(filepath, 'r') as f:
            raw_data = yaml.safe_load(f)

        goal_msg = NavigateThroughPoses.Goal()
        goal_msg.behavior_tree = ''
        goal_msg.poses = []

        for i, pose_dict in enumerate(raw_data):
            p = PoseStamped()
            p.header.frame_id = 'map'
            p.header.stamp = self.get_clock().now().to_msg()
            p.pose.position.x = pose_dict['position']['x']
            p.pose.position.y = pose_dict['position']['y']
            p.pose.position.z = 0.0  # 보통 2D SLAM에서는 z=0

            p.pose.orientation.x = pose_dict['orientation']['x']
            p.pose.orientation.y = pose_dict['orientation']['y']
            p.pose.orientation.z = pose_dict['orientation']['z']
            p.pose.orientation.w = pose_dict['orientation']['w']

            # z값이 0.2인 데이터는 무시 (마커 시각화용으로 추정)
            if pose_dict['position']['z'] < 0.1:
                goal_msg.poses.append(p)

        self.get_logger().info(f"📍 Sending {len(goal_msg.poses)} waypoints...")
        send_goal_future = self.client.send_goal_async(goal_msg)
        send_goal_future.add_done_callback(self.goal_response_callback)

    def goal_response_callback(self, future):
        goal_handle = future.result()
        if not goal_handle.accepted:
            self.get_logger().error('🚫 Goal rejected by action server.')
            return

        self.get_logger().info('🚀 Goal accepted. Navigating through waypoints...')
        result_future = goal_handle.get_result_async()
        result_future.add_done_callback(self.result_callback)

    def result_callback(self, future):
        result = future.result().result
        self.get_logger().info(f'✅ Navigation result: {result}')
        rclpy.shutdown()

def main():
    rclpy.init()

    replayer = WaypointReplayer()  # ← 클래스 인스턴스
    rclpy.spin(replayer)

    replayer.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

