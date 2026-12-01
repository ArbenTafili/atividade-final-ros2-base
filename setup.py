from glob import glob
import os

from setuptools import find_packages, setup

package_name = 'atividade_final_base'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='aluno',
    maintainer_email='aluno@todo.todo',
    description='Esqueleto da Atividade Final (POIs + Nav2)',
    license='MIT',
    entry_points={
        'console_scripts': [
            'missao = atividade_final_base.missao:main',
        ],
    },
)
