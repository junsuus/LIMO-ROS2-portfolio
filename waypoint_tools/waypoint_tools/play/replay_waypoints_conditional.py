import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from nav2_msgs.action import NavigateToPose
from std_msgs.msg import String
from rclpy.action import ActionClient
import yaml
import time
import os

class ConditionalWaypointReplayer(Node):
    def __init__(self):
        super().__init__('conditional_waypoint_replayer')

        # 기본 경로
        self.initial_waypoint_file = os.path.expanduser('~/basic_route.yaml')
        self.qr1_waypoint_file = os.path.expanduser('~/route_qr1.yaml')
        self.qr2_waypoint_file = os.path.expanduser('~/route_qr2.yaml')

        self.pose_publisher = self.create_publisher(PoseStamped, '/goal_pose', 10)
        self.cli = ActionClient(self, NavigateToPose, 'navigate_to_pose')
        self.declare_parameter('wait_for_qr', True)

        # 신호등 및 QR 토픽 구독
        self.traffic_light_sub = self.create_subscription(
            String, '/traffic_light_state', self.traffic_light_callback, 10)
        self.qr_sub = self.create_subscription(
            String, '/qr_code_result', self.qr_callback, 10)

        # 상태 변수
        self.waypoints = []
        self.qr_value = None
        self.traffic_ready = False
        self.current_index = 0
        self.state = 'INITIAL'

        # 실행 시작
        self.load_waypoints(self.initial_waypoint_file)
        self.timer = self.create_timer(1.0, self.run_step)

    def load_waypoints(self, filepath):
        self.get_logger().info(f'📂 Loading waypoints from {filepath}')
        with open(filepath, 'r') as file:
            data = yaml.safe_load(file)

        self.waypoints = []
        for pose in data['waypoints']:
            pose_msg = PoseStamped()
            pose_msg.header.frame_id = 'map'
            pose_msg.pose.position.x = pose['position']['x']
            pose_msg.pose.position.y = pose['position']['y']
            pose_msg.pose.position.z = pose['position']['z']
            pose_msg.pose.orientation.x = pose['orientation']['x']
            pose_msg.pose.orientation.y = pose['orientation']['y']
            pose_msg.pose.orientation.z = pose['orientation']['z']
            pose_msg.pose.orientation.w = pose['orientation']['w']
            self.waypoints.append(pose_msg)

    def traffic_light_callback(self, msg):
        if msg.data == 'LEFT':
            self.traffic_ready = True
            self.get_logger().info('🟢 좌회전 신호 인식됨. 계속 주행.')
        else:
            self.traffic_ready = False
            self.get_logger().info('🔴 좌회전 신호 아님. 대기 중.')

    def qr_callback(self, msg):
        self.qr_value = msg.data
        self.get_logger().info(f'📸 QR코드 인식: {self.qr_value}')
        if self.qr_value == '1':
            self.load_waypoints(self.qr1_waypoint_file)
        elif self.qr_value == '2':
            self.load_waypoints(self.qr2_waypoint_file)
        self.current_index = 0
        self.state = 'QR'

    def run_step(self):
        if self.current_index >= len(self.waypoints):
            self.get_logger().info('✅ 모든 웨이포인트 주행 완료')
            return

        # 신호등 대기 조건
        if self.state == 'INITIAL' and self.current_index == 1:
            if not self.traffic_ready:
                self.get_logger().info('🚦 신호 대기 중...')
                return
            else:
                self.get_logger().info('🚦 신호 통과, 주행 계속')
                self.state = 'AFTER_SIGNAL'

        pose = self.waypoints[self.current_index]
        self.get_logger().info(f'🚩 웨이포인트 {self.current_index + 1} 이동 중...')
        self.send_goal(pose)
        self.current_index += 1

    def send_goal(self, pose):
        goal_msg = NavigateToPose.Goal()
        goal_msg.pose = pose

        self.cli.wait_for_server()
        send_goal_future = self.cli.send_goal_async(goal_msg)
        rclpy.spin_until_future_complete(self, send_goal_future)
        goal_handle = send_goal_future.result()

        if not goal_handle.accepted:
            self.get_logger().error('❌ Goal rejected')
            return

        result_future = goal_handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        self.get_logger().info('✅ Goal 완료')

def main(args=None):
    rclpy.init(args=args)
    node = ConditionalWaypointReplayer()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
