"""
开发：Excellent（11964948@qq.com）
功能：Fundev - AI 开发驾驭工具
作用：作为宿主内治理层，规范宿主 AI 按商业级流程交付研发资产
创建时间：2025-12-30
最后修改：2025-12-30
"""

import sys

MIN_PYTHON = (3, 12)
if sys.version_info < MIN_PYTHON:
    raise RuntimeError("Fundev 需要 Python 3.12 或更高版本。请使用新版 Python 重新安装。")

__version__ = "4.5.0"
__author__ = "Excellent"
__description__ = "AI 开发驾驭工具 · AI Coding Harness"
