"""Pytest configuration and fixtures for FIFA World Cup Predictor.

This module provides shared pytest configuration and fixtures used across
all test modules:
- System path setup for imports
- Database fixtures
- Flask app fixtures
- Test client fixtures

All tests automatically receive fixtures from this module through pytest's
fixture discovery mechanism.
"""

import sys
import os

# Add parent directory to path so we can import backend module
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
