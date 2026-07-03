from setuptools import find_packages, setup

package_name = 'mission_executor'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='kiran',
    maintainer_email='kirannath.c@rosh.ai',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    extras_require={
        'test': [
            'pytest',
        ],
    },
    entry_points={
        'console_scripts': [
            'hardcoded_loop = mission_executor.hardcoded_loop:main',
            'mission_runner = mission_executor.mission_runner:main',
        ],
    },
)
