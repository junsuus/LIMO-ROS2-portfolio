import rclpy
from rclpy.node import Node
from std_msgs.msg import String
import subprocess
import time

class QRNavigationSwitcher(Node):
    def __init__(self):
        super().__init__('qr_navigation_switcher')
        self.subscription = self.create_subscription(
            String,
            '/qr_code_result',
            self.qr_callback,
            10)
        self.received = False

    def qr_callback(self, msg):
        if self.received:
            return  # 이미 처리한 QR이면 무시
        self.received = True

        qr_value = msg.data.strip()
        self.get_logger().info(f'📦 QR 코드: {qr_value}')

        if qr_value == '1':
            yaml_path = '/home/agilex/waypoints_qr1.yaml'
        elif qr_value == '2':
            yaml_path = '/home/agilex/waypoints_qr2.yaml'
        else:
            self.get_logger().warn('QR 값이 1 또는 2가 아님, 대기 상태')
            return

        self.get_logger().info(f'🚗 경로 실행: {yaml_path}')
        subprocess.Popen(['ros2', 'run', 'waypoint_tools', 'replay_waypoints_from_yaml', yaml_path])
        # subprocess.Popen은 비동기 실행입니다. 필요 시 os.system으로도 가능

def main(args=None):
    rclpy.init(args=args)
    node = QRNavigationSwitcher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()

