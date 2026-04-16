from setuptools import setup

package_name = 'traffic_light_tools'

setup(
    name=package_name,
    version='0.0.1',
    packages=[package_name],
    data_files=[
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools', 'opencv-python', 'numpy'],
    zip_safe=True,
    maintainer='agilex',
    maintainer_email='your@email.com',
    description='Traffic light detection using OpenCV',
    license='MIT',
    entry_points={
        'console_scripts': [
            'detect_traffic_light_node = traffic_light_tools.detect_traffic_light_node:main',
        ],
    },
)

