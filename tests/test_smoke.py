"""Smoke test for the CI/CD pipeline (Module 4).

The kata code does not exist yet; it is implemented with TDD in Module 5.
This test only proves that the Docker image runs pytest on Python 3.12.
"""

import sys


def test_docker_image_runs_python_3_12():
    # GIVEN the test suite runs inside the Docker image
    # WHEN the Python version is read
    version = sys.version_info[:2]
    # THEN it is Python 3.12
    assert version == (3, 12)
