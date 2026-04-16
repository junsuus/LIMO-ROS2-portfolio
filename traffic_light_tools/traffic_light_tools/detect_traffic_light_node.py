# detect_traffic_light_node.py
import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image
import cv2
from cv_bridge import CvBridge

class TrafficLightDetector(Node):
    def __init__(self):
        super().__init__('traffic_light_detector')
        self.subscription = self.create_subscription(
            Image,
            '/camera/color/image_raw',  # 카메라 토픽
            self.image_callback,
            10)
        self.publisher_ = self.create_publisher(String, '/traffic_light_status', 10)
        self.br = CvBridge()
        self.sent_signal = False  # 중복 전송 방지
        self.get_logger().info('🚦 Traffic Light Detector Node Initialized')

    def image_callback(self, msg):
        frame = self.br.imgmsg_to_cv2(msg, desired_encoding='bgr8')

        # === ROI 설정 ===
        # 좌상단 (350, 310), 우하단 (440, 357)
        x1, y1 = 334, 300
        x2, y2 = 402, 316
        roi = frame[y1:y2, x1:x2]

        # 디버깅용 박스 표시
        cv2.rectangle(frame, (x1, y1), (x2, y2), (255, 0, 0), 2)

        # === HSV 변환 및 마스크 생성 ===
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        lower_green = (40, 100, 100)
        upper_green = (80, 255, 255)
        mask = cv2.inRange(hsv, lower_green, upper_green)

        # === 초록색 비율 계산 ===
        green_ratio = cv2.countNonZero(mask) / (roi.shape[0] * roi.shape[1])

        if green_ratio > 0.03:  # 초록색 비율 5% 이상이면 좌회전 신호
            if not self.sent_signal:
                self.publisher_.publish(String(data='left'))
                self.get_logger().info('✅ ROI 안 좌회전 신호 감지됨 - go 발행')
                self.sent_signal = True
        else:
            self.sent_signal = False

        # === 디버깅용 화면 출력 ===
        cv2.imshow('Traffic Light Detection', frame)
        cv2.imshow('Green Mask', mask)
        cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = TrafficLightDetector()
    rclpy.spin(node)
    rclpy.shutdown()
    cv2.destroyAllWindows()

if __name__ == '__main__':
    main()

