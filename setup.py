"""
编译器项目安装配置
"""

from setuptools import setup, find_packages

setup(
    name="simple-compiler",
    version="1.0.0",
    description="一个简单的编译原理课程设计项目",
    author="王铭昌，孔维正，孟迁",
    packages=find_packages(),
    python_requires=">=3.6",
)