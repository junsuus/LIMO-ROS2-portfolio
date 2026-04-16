import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
import cv2
from pyzbar.pyzbar import decode

class QRCodeDetector(Node):
    def __init__(self):
        super().__init__('qr_code_detector')
        self.subscription = self.create_subscription(
            Image,
            '/camera/color/image_raw',  # ← 사용 중인 카메라 토픽으로 수정 가능
            self.image_callback,
            10)
        self.publisher = self.create_publisher(String, '/qr_code_result', 10)
        self.bridge = CvBridge()
        self.get_logger().info('✅ QR Code Detector Node Started')

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'CV bridge error: {e}')
            return

        decoded_objects = decode(frame)
        for obj in decoded_objects:
            qr_value = obj.data.decode('utf-8')
            self.get_logger().info(f'📷 Detected QR Code: {qr_value}')
            msg = String()
            msg.data = qr_value
            self.publisher.publish(msg)

def main(args=None):
    rclpy.init(args=args)
    node = QRCodeDetector()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

