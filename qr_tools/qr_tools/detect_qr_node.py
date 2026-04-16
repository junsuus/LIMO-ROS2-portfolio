# detect_qr_node.py
# 위치: ~/wego_ws/src/qr_tools/qr_tools/detect_qr_node.py

import rclpy
from rclpy.node import Node
from std_msgs.msg import String
from sensor_msgs.msg import Image
import cv2
from cv_bridge import CvBridge
import numpy as np

class QRCodeDetector(Node):
    def __init__(self):
        super().__init__('qr_detector')
        self.bridge = CvBridge()
        self.qr_pub = self.create_publisher(String, '/qr_result', 10)
        self.subscription = self.create_subscription(Image, '/camera/color/image_raw', self.image_callback, 10)
        self.qr_detector = cv2.QRCodeDetector()
        self.last_detected = None
        self.get_logger().info('📷 QR 코드 인식 노드 초기화 완료')

    def image_callback(self, msg):
        try:
            frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        except Exception as e:
            self.get_logger().error(f'CV 변환 오류: {e}')
            return

        # QR 코드 감지
        data, bbox, _ = self.qr_detector.detectAndDecode(frame)

        if data:
            if data != self.last_detected and data in ['1', '2']:
                self.last_detected = data
                self.qr_pub.publish(String(data=data))
                self.get_logger().info(f'📦 QR 코드 감지됨: {data}')

        # 디버깅용: bounding box 그리기
        if bbox is not None and len(bbox) > 0:
            bbox = bbox.astype(int)
            for i in range(len(bbox[0])):
                pt1 = tuple(bbox[0][i])
                pt2 = tuple(bbox[0][(i+1) % len(bbox[0])])
                cv2.line(frame, pt1, pt2, (255, 0, 0), 2)
            cv2.putText(frame, data, (bbox[0][0][0], bbox[0][0][1] - 10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

        # 창 띄우기 (필요 시 주석 해제)
        # cv2.imshow('QR Detection', frame)
        # cv2.waitKey(1)

def main(args=None):
    rclpy.init(args=args)
    node = QRCodeDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    rclpy.shutdown()

if __name__ == '__main__':
    main()

