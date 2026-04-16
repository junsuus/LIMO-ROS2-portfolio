import rclpy
from rclpy.node import Node
from geometry_msgs.msg import PoseStamped
from std_msgs.msg import String
import yaml
import time
import os

class WaypointReplayer(Node):
    def __init__(self):
        super().__init__('waypoint_replayer')
        self.publisher_ = self.create_publisher(PoseStamped, '/goal_pose', 10)
        self.pose_subscriber = self.create_subscription(PoseStamped, '/amcl_pose', self.pose_callback, 10)
        self.current_pose = None
        self.goal_reached = True
        self.goal_threshold = 0.3
        self.timer = self.create_timer(0.5, self.timer_callback)
        self.goal_list = []
        self.goal_index = 0
        self.loading_done = False
        self.start()

    def start(self):
        base_path = os.path.expanduser('~')
        file1 = os.path.join(base_path, 'waypoints_1.yaml')
        file2 = os.path.join(base_path, 'waypoints_2.yaml')
        file3_qr1 = os.path.join(base_path, 'waypoints_3.yaml')
        file4_qr2 = os.path.join(base_path, 'waypoints_4.yaml')

        self.get_logger().info("🧭 [1/4] 기본 주행 시작 (waypoints_1.yaml)")
        self.load_and_run(file1)

        self.get_logger().info("🚦 [2/4] 좌회전 신호 대기 중...")
        self.wait_for_traffic_light()

        self.get_logger().info("🛣️ [3/4] 신호 인식됨, 주행 재개 (waypoints_2.yaml)")
        self.load_and_run(file2)

        self.get_logger().info("📷 [4/4] QR 인식 대기 중...")
        qr_result = self.wait_for_qr_code()

        if qr_result == '1':
            self.get_logger().info("📦 QR 결과: 1 → waypoints_3.yaml")
            self.load_and_run(file3_qr1)
        elif qr_result == '2':
            self.get_logger().info("📦 QR 결과: 2 → waypoints_4.yaml")
            self.load_and_run(file4_qr2)
        else:
            self.get_logger().warn("⚠️ QR 값이 1도 2도 아님. 중단")

    def load_and_run(self, yaml_path):
        try:
            with open(yaml_path, 'r') as f:
                data = yaml.safe_load(f)
            if isinstance(data, list):
                goals = data
            elif 'waypoints' in data:
                goals = data['waypoints']
            else:
                raise ValueError("올바르지 않은 YAML 구조")

            self.goal_list = goals
            self.goal_index = 0
            self.goal_reached = True
            self.loading_done = True

            while self.goal_index < len(self.goal_list):
                rclpy.spin_once(self)
        except Exception as e:
            self.get_logger().error(f"❌ {yaml_path} 로딩 실패: {e}")

    def timer_callback(self):
        if self.loading_done and self.goal_reached and self.goal_index < len(self.goal_list):
            goal = self.goal_list[self.goal_index]
            pose = PoseStamped()
            pose.header.frame_id = 'map'
            pose.header.stamp = self.get_clock().now().to_msg()
            pose.pose.position.x = goal['position']['x']
            pose.pose.position.y = goal['position']['y']
            pose.pose.position.z = goal['position'].get('z', 0.0)
            pose.pose.orientation.x = goal['orientation']['x']
            pose.pose.orientation.y = goal['orientation']['y']
            pose.pose.orientation.z = goal['orientation']['z']
            pose.pose.orientation.w = goal['orientation']['w']
            self.publisher_.publish(pose)
            self.get_logger().info(f"🚩 Waypoint {self.goal_index + 1} 전송됨")
            self.goal_reached = False

    def pose_callback(self, msg):
        self.current_pose = msg.pose
        if not self.goal_reached and self.goal_index < len(self.goal_list):
            goal = self.goal_list[self.goal_index]
            dx = goal['position']['x'] - self.current_pose.position.x
            dy = goal['position']['y'] - self.current_pose.position.y
            dist = (dx ** 2 + dy ** 2) ** 0.5
            if dist < self.goal_threshold:
                self.get_logger().info(f"✅ Waypoint {self.goal_index + 1} 도착")
                self.goal_index += 1
                self.goal_reached = True

    def wait_for_traffic_light(self):
        sub = self.create_subscription(String, '/traffic_light_status', lambda m: self._set_msg('traffic', m), 10)
        self.traffic_result = None
        while rclpy.ok() and self.traffic_result is None:
            rclpy.spin_once(self)
        self.destroy_subscription(sub)

    def wait_for_qr_code(self):
        sub = self.create_subscription(String, '/qr_result', lambda m: self._set_msg('qr', m), 10)
        self.qr_result = None
        while rclpy.ok() and self.qr_result is None:
            rclpy.spin_once(self)
        self.destroy_subscription(sub)
        return self.qr_result

    def _set_msg(self, mode, msg):
        if mode == 'traffic':
            if msg.data == 'left':
                self.traffic_result = True
        elif mode == 'qr':
            if msg.data in ['1', '2']:
                self.qr_result = msg.data


def main(args=None):
    rclpy.init(args=args)
    node = WaypointReplayer()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
