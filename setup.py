from setuptools import find_packages, setup

package_name = 'smart_energy_robot'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
    ('share/ament_index/resource_index/packages',
        ['resource/' + package_name]),
    ('share/' + package_name, ['package.xml']),
    ('share/' + package_name + '/config', ['config/waypoints.yaml']),
    ('share/' + package_name + '/pddl', [
    'pddl/smart_energy_domain.pddl',
    'pddl/smart_energy_problem.pddl'
]),
    ('share/' + package_name + '/behavior_trees_xml', ['behavior_trees_xml/smart_energy_bt.xml']),
],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='master26',
    maintainer_email='master26@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'smart_energy_manager = smart_energy_robot.smart_energy_manager:main',
            'pddl_plan_demo = smart_energy_robot.pddl_plan_demo:main',
            'bt_executor = smart_energy_robot.bt_executor:main',
        ],
    },
)
