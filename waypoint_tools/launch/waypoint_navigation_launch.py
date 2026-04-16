from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        # 신호등 인식 노드
        Node(
            package='traffic_light_tools',
            executable='detect_traffic_light_node',
            name='traffic_light_detector',
            output='screen'
        ),

        # QR 인식 노드
        Node(
            package='qr_tools',
            executable='detect_qr_node',
            name='qr_detector',
            output='screen'
        ),

        # 웨이포인트 재생 노드
        Node(
            package='waypoint_tools',
            executable='replay_waypoints_from_yaml',
            name='waypoint_replayer',
            output='screen'
        )
    ])
