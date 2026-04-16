from setuptools import setup

package_name = 'waypoint_tools'

setup(
    name=package_name,
    version='0.0.0',
    packages=['waypoint_tools', 'waypoint_tools.save', 'waypoint_tools.play','waypoint_tools.qr',],
    data_files=[
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/waypoint_navigation_launch.py']),
    ],
    install_requires=['setuptools', 'pyyaml'],
    zip_safe=True,
    maintainer='agilex',
    maintainer_email='you@example.com',
    description='Waypoint tools for RViz2',
    license='MIT',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'save_waypoints_from_marker = waypoint_tools.save.save_waypoints_from_marker:main',
            'replay_waypoints_from_yaml = waypoint_tools.play.replay_waypoints_from_yaml:main',
            'qr_code_detector = waypoint_tools.qr.qr_code_detector:main',
            'qr_navigation_switcher = waypoint_tools.qr.qr_navigation_switcher:main',
            'replay_waypoints_from_yaml1 = waypoint_tools.play.replay_waypoints_from_yaml1:main',

        ],
    },
)

