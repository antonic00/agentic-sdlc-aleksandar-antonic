"""Infrastructure constraint tests (docs/user-stories/navigation.md)."""

import pathlib


def test_nav_infra_001_4_s1_given_navigation_py_when_inspected_then_no_io_calls():
    # GIVEN the file src/navigation.py exists
    source = pathlib.Path("src/navigation.py").read_text()

    # WHEN its source is inspected for I/O call strings
    # THEN none of those strings appear anywhere in src/navigation.py
    assert "print(" not in source
    assert "open(" not in source
    assert "sys.exit(" not in source
