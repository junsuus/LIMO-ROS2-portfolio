import rclpy
from rclpy.node import Node
from visualization_msgs.msg import MarkerArray
import yaml

class MarkerPoseSaver(Node):
    def __init__(self):
        super().__init__('marker_pose_saver')
        self.create_subscription(MarkerArray, '/waypoints', self.marker_callback, 10)

    def marker_callback(self, msg):
        poses = []
        for marker in msg.markers:
            if marker.type in [2, 9]:  # text or sphere marker
                p = marker.pose.position
                o = marker.pose.orientation
                poses.append({
                    'position': {'x': p.x, 'y': p.y, 'z': p.z},
                    'orientation': {'x': o.x, 'y': o.y, 'z': o.z, 'w': o.w}
                })

        with open('/home/agilex/rviz_waypoints.yaml', 'w') as f:
            yaml.dump(poses, f)

        self.get_logger().info(f'✅ Saved {len(poses)} poses to /home/agilex/rviz_waypoints.yaml')
        self.destroy_node()  # 저장한 후 자동 종료

def main(args=None):
    rclpy.init(args=args)
    node = MarkerPoseSaver()
    rclpy.spin(node)  # spin_once → spin으로 변경
    rclpy.shutdown()

