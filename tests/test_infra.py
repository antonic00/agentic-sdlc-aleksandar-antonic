"""Infrastructure constraint tests (docs/user-stories/navigation.md)."""

import pathlib
import subprocess
import sys

ROOT = pathlib.Path("/app")


def test_nav_infra_001_1_s3_given_repo_when_inspected_then_portability_files():
    # GIVEN the repository has been cloned from version control

    # WHEN the root of the repository is inspected for the three portability files
    dockerignore = ROOT / ".dockerignore"
    gitattributes = ROOT / ".gitattributes"
    requirements = ROOT / "requirements.txt"

    # THEN .dockerignore exists and contains a line excluding .git
    assert dockerignore.exists(), ".dockerignore must exist"
    di_lines = dockerignore.read_text().splitlines()
    assert ".git" in di_lines, ".dockerignore must contain a '.git' line"

    # THEN .gitattributes contains the line '* text=auto eol=lf'
    assert gitattributes.exists(), ".gitattributes must exist"
    ga_lines = gitattributes.read_text().splitlines()
    assert "* text=auto eol=lf" in ga_lines

    # THEN requirements.txt contains exactly pytest==9.2.0 and no other packages
    req_lines = [
        ln.strip() for ln in requirements.read_text().splitlines() if ln.strip()
    ]
    assert req_lines == ["pytest==9.2.0"]


def test_nav_infra_002_2_s1_given_grid_with_obstacles_when_execute_then_in_memory():
    # GIVEN Grid with obstacles and Rover constructed in memory
    from navigation import Rover
    from terrain import Grid

    grid = Grid(width=10, height=10, obstacles={(0, 2), (3, 7)})
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("FFF") is called
    (final_x, final_y, final_dir), blocked = rover.execute("FFF")

    # THEN blocked-events has two entries for (0, 2, "N"); final state is (0, 1, "N")
    assert blocked == [(0, 2, "N"), (0, 2, "N")]
    assert (final_x, final_y, final_dir) == (0, 1, "N")


def test_nav_infra_001_4_s1_given_navigation_py_when_inspected_then_no_io_calls():
    # GIVEN the file src/navigation.py exists
    source = pathlib.Path("src/navigation.py").read_text()

    # WHEN its source is inspected for I/O call strings
    # THEN none of those strings appear anywhere in src/navigation.py
    assert "print(" not in source
    assert "open(" not in source
    assert "sys.exit(" not in source


def test_nav_infra_002_4_s1_given_nav_terrain_py_when_inspected_then_no_io_calls():
    # GIVEN the files src/navigation.py and src/terrain.py exist
    nav_source = pathlib.Path("src/navigation.py").read_text()
    terrain_source = pathlib.Path("src/terrain.py").read_text()

    # WHEN both files are inspected for I/O call strings
    # THEN none of those strings appear in either file
    for source in (nav_source, terrain_source):
        assert "print(" not in source
        assert "open(" not in source
        assert "sys.exit(" not in source


def test_mc_infra_001_1_s1_given_bundled_example_when_default_cmd_then_correct_output():
    # GIVEN examples/mission.txt is bundled (5x5 grid, obstacle 2 2, rover 0 0 N, FFRFF)
    # and the CLI entry point exists in src/mission_control.py

    # WHEN python src/mission_control.py examples/mission.txt is executed from /app
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", "examples/mission.txt"],
        capture_output=True,
        text=True,
    )

    # THEN stdout contains exactly "BLOCKED 2 2 E\n1 2 E" and exit code is 0
    assert result.returncode == 0
    assert result.stdout.strip() == "BLOCKED 2 2 E\n1 2 E"


def test_mc_infra_001_4_s2_given_nav_terrain_py_when_inspected_then_no_io_calls():
    # GIVEN the files src/terrain.py and src/navigation.py exist
    terrain_source = pathlib.Path("src/terrain.py").read_text()
    nav_source = pathlib.Path("src/navigation.py").read_text()

    # WHEN both files are inspected for the strings print(, open(, and sys.exit(
    # THEN none of those strings appear in either file
    for source in (terrain_source, nav_source):
        assert "print(" not in source
        assert "open(" not in source
        assert "sys.exit(" not in source


def test_terrain_infra_001_2_s1_given_grid_in_memory_when_wrap_0_10_then_0_0():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set()) constructed in memory
    from terrain import Grid

    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(0, 10) is called
    result = grid.wrap(0, 10)

    # THEN the return value is (0, 0)
    assert result == (0, 0)


def test_terrain_infra_001_4_s1_given_terrain_py_when_inspected_then_no_io_calls():
    # GIVEN the file src/terrain.py exists
    source = pathlib.Path("src/terrain.py").read_text()

    # WHEN its source is inspected for I/O call strings
    # THEN none of those strings appear anywhere in src/terrain.py
    assert "print(" not in source
    assert "open(" not in source
    assert "sys.exit(" not in source
