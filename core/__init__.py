# core/__init__.py
"""
Core modules for AutoTestPro
"""

__version__ = "2.0.0"
__author__ = "Your Team"

from .web_tester import WebTester
from .security_scanner import SecurityScanner

__all__ = ['WebTester', 'SecurityScanner']