from setuptools import setup

package_name = 'car_robot_description'

setup(
    name=package_name,
    version='0.0.1',
    packages=[],
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', ['launch/display.launch.py']),
        ('share/' + package_name + '/urdf', ['urdf/car_robot.urdf']),
        ('share/' + package_name + '/config', ['config/display.rviz']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Your Name',
    maintainer_email='you@email.com',
    description='Four-wheel car robot description (URDF + RViz2)',
    license='Apache-2.0',
    tests_require=['pytest'],
    entry_points={},
)
