"""Smoke test verifying the Docker image runs Python 3.12 (NAV-INFRA-001.1-S1)."""

import sys


def test_nav_infra_001_1_s1_given_image_when_run_then_python_3_12():
    # GIVEN the test suite runs inside the Docker image
    # WHEN the Python version is read
    version = sys.version_info[:2]
    # THEN it is Python 3.12
    assert version == (3, 12)
