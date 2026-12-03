"""E2E tests for Mission Control (docs/user-stories/mission-control.md)."""

import subprocess
import sys

import pytest

import mission_control
from mission_control import ValidationError


def test_mc_be_001_1_s1_given_4group_file_when_parse_then_grid_and_rover_state(
    tmp_path,
):
    # GIVEN a file with groups: "10 10" / "2 4\n3 7" / "0 0 N" / "FFRFF"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n2 4\n3 7\n\n0 0 N\n\nFFRFF\n")

    # WHEN the parser processes the file
    grid, x, y, direction, commands = mission_control._parse(str(input_file))

    # THEN Grid has width=10, height=10, obstacles={(2,4),(3,7)};
    #      rover state x=0, y=0, direction="N"; commands="FFRFF"
    assert grid.width == 10
    assert grid.height == 10
    assert grid.obstacles == {(2, 4), (3, 7)}
    assert x == 0
    assert y == 0
    assert direction == "N"
    assert commands == "FFRFF"


def test_mc_be_001_1_s2_given_3group_file_when_parse_then_empty_obstacles(tmp_path):
    # GIVEN a file with groups: "10 10" / "0 0 N" / "FFRFF"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFFRFF\n")

    # WHEN the parser processes the file
    grid, x, y, direction, commands = mission_control._parse(str(input_file))

    # THEN Grid has width=10, height=10, obstacles=set();
    #      rover state x=0, y=0, direction="N"; commands="FFRFF"
    assert grid.width == 10
    assert grid.height == 10
    assert grid.obstacles == set()
    assert x == 0
    assert y == 0
    assert direction == "N"
    assert commands == "FFRFF"


def test_mc_be_001_1_s3_given_file_with_comments_when_parse_then_same_result(
    tmp_path,
):
    # GIVEN a file with # comment lines interspersed among data lines
    input_file = tmp_path / "mission.txt"
    input_file.write_text(
        "# grid size\n10 10\n\n# rover start\n0 0 N\n\n# commands\nRRR\n"
    )

    # WHEN the parser processes the file
    grid, x, y, direction, commands = mission_control._parse(str(input_file))

    # THEN same Grid, rover state, and commands as if comments were absent
    assert grid.width == 10
    assert grid.height == 10
    assert grid.obstacles == set()
    assert x == 0
    assert y == 0
    assert direction == "N"
    assert commands == "RRR"


def test_mc_be_001_2_s1_given_clear_grid_when_main_then_single_output_line(
    tmp_path, capsys
):
    # GIVEN parsed input: Grid(10,10,set()), rover start (0,0,"N"), commands "FFRFF"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFFRFF\n")

    # WHEN main() runs the simulation and formats the output
    mission_control.main(str(input_file))

    # THEN stdout contains exactly one line: "2 2 E"
    captured = capsys.readouterr()
    assert captured.out.strip() == "2 2 E"
    assert len(captured.out.strip().splitlines()) == 1


def test_mc_be_001_2_s2_given_obstacle_when_main_then_blocked_before_final(
    tmp_path, capsys
):
    # GIVEN parsed input: Grid(10,10,{(0,2)}), rover start (0,0,"N"), commands "FFF"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 2\n\n0 0 N\n\nFFF\n")

    # WHEN main() runs the simulation and formats the output
    mission_control.main(str(input_file))

    # THEN stdout contains exactly three lines in order:
    #      "BLOCKED 0 2 N", "BLOCKED 0 2 N", "0 1 N"
    captured = capsys.readouterr()
    assert captured.out.strip() == "BLOCKED 0 2 N\nBLOCKED 0 2 N\n0 1 N"


def test_nav_story_001_s1_given_0_0_n_when_f_then_0_1_n(tmp_path, capsys):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nF\n")

    # WHEN the command sequence F is executed
    mission_control.main(str(input_file))

    # THEN the simulator outputs "0 1 N"
    captured = capsys.readouterr()
    assert captured.out.strip() == "0 1 N"


def test_nav_story_001_s2_given_0_0_n_when_ffrff_then_2_2_e(tmp_path, capsys):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFFRFF\n")

    # WHEN the command sequence FFRFF is executed
    mission_control.main(str(input_file))

    # THEN the simulator outputs "2 2 E" and no BLOCKED lines appear
    captured = capsys.readouterr()
    assert captured.out.strip() == "2 2 E"


def test_nav_story_001_s3_given_0_0_n_when_rrr_then_0_0_w(tmp_path, capsys):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nRRR\n")

    # WHEN the command sequence RRR is executed
    mission_control.main(str(input_file))

    # THEN the simulator outputs "0 0 W"
    captured = capsys.readouterr()
    assert captured.out.strip() == "0 0 W"


def test_nav_story_001_s4_given_0_0_n_when_l_then_0_0_w(tmp_path, capsys):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nL\n")

    # WHEN the command sequence L is executed
    mission_control.main(str(input_file))

    # THEN the simulator outputs "0 0 W"
    captured = capsys.readouterr()
    assert captured.out.strip() == "0 0 W"


def test_nav_story_002_s1_given_obstacle_at_0_2_when_ff_then_blocked_and_final(
    tmp_path, capsys
):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 grid with obstacle at (0, 2)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 2\n\n0 0 N\n\nFF\n")

    # WHEN the command sequence FF is executed
    mission_control.main(str(input_file))

    # THEN stdout contains exactly "BLOCKED 0 2 N\n0 1 N"
    captured = capsys.readouterr()
    assert captured.out.strip() == "BLOCKED 0 2 N\n0 1 N"


def test_nav_story_002_s2_given_obstacle_at_0_2_when_fff_then_two_blocked_lines(
    tmp_path, capsys
):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 grid with obstacle at (0, 2)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 2\n\n0 0 N\n\nFFF\n")

    # WHEN the command sequence FFF is executed
    mission_control.main(str(input_file))

    # THEN stdout contains exactly two BLOCKED lines then the final position
    captured = capsys.readouterr()
    assert captured.out.strip() == "BLOCKED 0 2 N\nBLOCKED 0 2 N\n0 1 N"


def test_nav_story_002_s3_given_rover_at_0_1_obstacle_at_0_2_when_f_then_blocked(
    tmp_path, capsys
):
    # GIVEN the rover starts at (0, 1) facing N on a 10x10 grid with obstacle at (0, 2)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 2\n\n0 1 N\n\nF\n")

    # WHEN the command sequence F is executed
    mission_control.main(str(input_file))

    # THEN stdout contains "BLOCKED 0 2 N" then "0 1 N"
    captured = capsys.readouterr()
    assert captured.out.strip() == "BLOCKED 0 2 N\n0 1 N"


def test_nav_story_002_s4_given_obstacle_at_0_1_when_frf_then_blocked_then_move_east(
    tmp_path, capsys
):
    # GIVEN the rover starts at (0, 0) facing N on a 10x10 grid with obstacle at (0, 1)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 1\n\n0 0 N\n\nFRF\n")

    # WHEN the command sequence FRF is executed
    mission_control.main(str(input_file))

    # THEN stdout contains "BLOCKED 0 1 N" then "1 0 E"
    captured = capsys.readouterr()
    assert captured.out.strip() == "BLOCKED 0 1 N\n1 0 E"


def test_mc_story_001_s4_given_blocked_moves_when_cli_then_blocked_then_final(
    tmp_path,
):
    # GIVEN an input file with 10x10 grid, obstacle at (0,2), rover at (0,0,N),
    #       commands FFF; file path passed as sole CLI arg
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 2\n\n0 0 N\n\nFFF\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stdout contains exactly the BLOCKED lines then the final position,
    #      and the process exits with code 0
    assert result.stdout.strip() == "BLOCKED 0 2 N\nBLOCKED 0 2 N\n0 1 N"
    assert result.returncode == 0


def test_mc_story_001_s3_given_file_with_comments_when_cli_then_0_0_w(tmp_path):
    # GIVEN an input file containing comment lines interspersed among data lines:
    #       "# grid size", "10 10", "# rover start", "0 0 N", "# commands", "RRR"
    input_file = tmp_path / "mission.txt"
    input_file.write_text(
        "# grid size\n10 10\n\n# rover start\n0 0 N\n\n# commands\nRRR\n"
    )

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stdout contains exactly "0 0 W" and the process exits with code 0
    assert result.stdout.strip() == "0 0 W"
    assert result.returncode == 0


def test_mc_story_001_s2_given_3group_no_obs_when_cli_then_2_2_e(tmp_path):
    # GIVEN an input file with 10x10 grid, no obstacles, rover at (0,0,N),
    #       commands FFRFF; file path passed as sole CLI arg
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFFRFF\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stdout contains exactly "2 2 E" and the process exits with code 0
    assert result.stdout.strip() == "2 2 E"
    assert result.returncode == 0


def test_mc_story_001_s1_given_4group_file_with_obs_when_cli_then_2_2_e(tmp_path):
    # GIVEN an input file with 10x10 grid, obstacles at (2,4) and (3,7),
    #       rover at (0,0,N), commands FFRFF; file path passed as sole CLI arg
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n2 4\n3 7\n\n0 0 N\n\nFFRFF\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stdout contains exactly "2 2 E" and the process exits with code 0
    assert result.stdout.strip() == "2 2 E"
    assert result.returncode == 0


def test_mc_infra_001_2_s1_given_valid_file_when_cli_runs_then_no_new_files(
    tmp_path,
):
    # GIVEN a valid three-group input file exists in a fresh tmp directory
    mission_file = tmp_path / "mission.txt"
    mission_file.write_text("10 10\n\n0 0 N\n\nFFFFF\n")
    mc_path = "/app/src/mission_control.py"

    # WHEN the CLI is run from that directory with the absolute path
    result = subprocess.run(  # nosec B603
        [sys.executable, mc_path, str(mission_file)],
        capture_output=True,
        text=True,
        cwd=str(tmp_path),
    )

    # THEN exit code is 0 and directory contents are exactly the input file
    assert result.returncode == 0
    contents = list(tmp_path.iterdir())
    assert contents == [mission_file]


def test_mc_infra_001_4_s1_given_valid_no_blocked_when_cli_then_one_stdout_line(
    tmp_path,
):
    # GIVEN a valid input file with no blocked moves
    mission_file = tmp_path / "mission.txt"
    mission_file.write_text("10 10\n\n0 0 N\n\nFF\n")
    mc_path = "/app/src/mission_control.py"

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, mc_path, str(mission_file)],
        capture_output=True,
        text=True,
    )

    # THEN exit code 0, stderr empty, exactly one stdout line in "x y direction" form
    assert result.returncode == 0
    assert result.stderr == ""
    lines = result.stdout.strip().splitlines()
    assert len(lines) == 1
    parts = lines[0].split()
    assert len(parts) == 3
    int(parts[0])  # x is an integer
    int(parts[1])  # y is an integer
    assert parts[2] in {"N", "S", "E", "W"}


def test_terrain_story_001_s1_given_0_9_n_on_10x10_when_f_then_0_0_n(tmp_path):
    # GIVEN the rover starts at (0, 9) facing N on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 9 N\n\nF\n")

    # WHEN the command sequence F is executed
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN the simulator outputs "0 0 N" and the process exits with code 0
    assert result.stdout.strip() == "0 0 N"
    assert result.returncode == 0


def test_terrain_story_001_s2_given_0_0_s_on_10x10_when_f_then_0_9_s(tmp_path):
    # GIVEN the rover starts at (0, 0) facing S on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 S\n\nF\n")

    # WHEN the command sequence F is executed
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN the simulator outputs "0 9 S" and the process exits with code 0
    assert result.stdout.strip() == "0 9 S"
    assert result.returncode == 0


def test_terrain_story_001_s3_given_9_0_e_on_10x10_when_f_then_0_0_e(tmp_path):
    # GIVEN the rover starts at (9, 0) facing E on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n9 0 E\n\nF\n")

    # WHEN the command sequence F is executed
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN the simulator outputs "0 0 E" and the process exits with code 0
    assert result.stdout.strip() == "0 0 E"
    assert result.returncode == 0


def test_terrain_story_001_s4_given_0_0_w_on_10x10_when_f_then_9_0_w(tmp_path):
    # GIVEN the rover starts at (0, 0) facing W on a 10x10 obstacle-free grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 W\n\nF\n")

    # WHEN the command sequence F is executed
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN the simulator outputs "9 0 W" and the process exits with code 0
    assert result.stdout.strip() == "9 0 W"
    assert result.returncode == 0


def test_mc_infra_002_2_s1_given_obstacle_outside_grid_when_parse_then_no_domain_obj(
    tmp_path, monkeypatch
):
    # GIVEN an input file whose obstacle section contains a coordinate outside the grid
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n12 4\n\n0 0 N\n\nFFFFF\n")

    # Stubs that fail the test if Grid or Rover is ever constructed
    def _grid_stub(*args, **kwargs):
        raise AssertionError("Grid was constructed but should not have been")

    def _rover_stub(*args, **kwargs):
        raise AssertionError("Rover was constructed but should not have been")

    monkeypatch.setattr(mission_control, "Grid", _grid_stub)
    monkeypatch.setattr(mission_control, "Rover", _rover_stub)

    # WHEN the simulator is run with that file
    with pytest.raises(ValidationError) as exc_info:
        mission_control._parse(str(input_file))

    # THEN a ValidationError is raised (not a bare Exception),
    #      the message describes the problem,
    #      and no Grid or Rover instance was constructed
    assert "12" in str(exc_info.value)


def test_mc_infra_002_4_s1_given_unknown_cmd_char_when_cli_then_stderr_exit1(
    tmp_path,
):
    # GIVEN an input file with a command string containing an unknown character X
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFXL\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN exit code 1, stderr contains exactly one line starting with "Error:",
    #      stdout is empty
    assert result.returncode == 1
    assert result.stdout == ""
    stderr_lines = result.stderr.strip().splitlines()
    assert len(stderr_lines) == 1
    assert stderr_lines[0].startswith("Error:")


def test_mc_be_002_1_s1_given_2group_file_when_parse_then_validation_error(tmp_path):
    # GIVEN a file producing only 2 non-comment, non-blank groups after stripping
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n")

    # WHEN the parser processes the file
    with pytest.raises(ValidationError) as exc_info:
        mission_control._parse(str(input_file))

    # THEN a validation error is raised with a message describing the wrong group count
    assert "group" in str(exc_info.value).lower()


def test_mc_be_002_1_s2_given_obstacle_outside_grid_when_parse_then_exact_msg(
    tmp_path,
):
    # GIVEN a four-group file with a 10x10 grid and obstacle coordinate (12, 4)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n12 4\n\n0 0 N\n\nFFFFF\n")

    # WHEN the parser processes the file
    with pytest.raises(ValidationError) as exc_info:
        mission_control._parse(str(input_file))

    # THEN a validation error is raised with the exact message
    assert (
        str(exc_info.value) == "obstacle coordinate (12, 4) is outside the grid (10x10)"
    )


def test_mc_be_002_1_s3_given_unknown_cmd_char_when_parse_then_exact_msg(tmp_path):
    # GIVEN a file with valid grid, valid rover start, and command string "FXL"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFXL\n")

    # WHEN the parser processes the file
    with pytest.raises(ValidationError) as exc_info:
        mission_control._parse(str(input_file))

    # THEN a validation error with the exact message naming the offending character
    assert str(exc_info.value) == "unknown command character 'X' in command string"


def test_mc_be_002_1_s4_given_rover_on_obstacle_when_parse_then_exact_msg(tmp_path):
    # GIVEN a four-group file: 10x10 grid, obstacle at (0,0), rover start (0,0,N)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0\n\n0 0 N\n\nFFFFF\n")

    # WHEN the parser processes the file
    with pytest.raises(ValidationError) as exc_info:
        mission_control._parse(str(input_file))

    # THEN a validation error with the exact message
    assert str(exc_info.value) == "rover starting position (0, 0) is an obstacle cell"


def test_mc_be_002_2_s1_given_bad_cmd_char_when_main_then_stderr_exit1(
    tmp_path, capsys
):
    # GIVEN main() is called with a path to a file whose command string contains 'X'
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFXL\n")

    # WHEN main() runs
    with pytest.raises(SystemExit) as exc_info:
        mission_control.main(str(input_file))

    # THEN stderr receives exactly the error line, stdout is empty, exit code 1
    #      stdout receives nothing, exit code is 1
    captured = capsys.readouterr()
    assert exc_info.value.code == 1
    assert (
        captured.err.strip() == "Error: unknown command character 'X' in command string"
    )
    assert captured.out == ""


def test_mc_story_002_s1_given_no_cli_arg_when_run_then_stderr_exit1():
    # GIVEN the simulator is invoked with no CLI arguments

    # WHEN the process starts
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py"],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line matching "Error: <description>",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    stderr_lines = result.stderr.strip().splitlines()
    assert len(stderr_lines) == 1
    assert stderr_lines[0].startswith("Error:")


def test_mc_story_002_s2_given_2group_file_when_cli_then_stderr_exit1(tmp_path):
    # GIVEN an input file that contains only two non-comment, non-blank groups
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line matching "Error: <description>",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    stderr_lines = result.stderr.strip().splitlines()
    assert len(stderr_lines) == 1
    assert stderr_lines[0].startswith("Error:")


def test_mc_story_002_s3_given_obstacle_outside_grid_when_cli_then_exact_stderr(
    tmp_path,
):
    # GIVEN an input file with 10x10 grid and obstacle coordinate (12, 4)
    #       which is outside [0, 10) x [0, 10)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n12 4\n\n0 0 N\n\nFFFFF\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line:
    #      "Error: obstacle coordinate (12, 4) is outside the grid (10x10)",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip() == (
        "Error: obstacle coordinate (12, 4) is outside the grid (10x10)"
    )


def test_mc_story_002_s4_given_unknown_cmd_char_when_cli_then_exact_stderr(tmp_path):
    # GIVEN an input file with valid grid, rover start, and command string
    #       containing the character 'X'
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFXL\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line:
    #      "Error: unknown command character 'X' in command string",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip() == (
        "Error: unknown command character 'X' in command string"
    )


def test_mc_story_002_s5_given_rover_on_obstacle_when_cli_then_exact_stderr(tmp_path):
    # GIVEN an input file with 10x10 grid, obstacle at (0, 0),
    #       and rover starting position (0, 0, N)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0\n\n0 0 N\n\nFFFFF\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line:
    #      "Error: rover starting position (0, 0) is an obstacle cell",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip() == (
        "Error: rover starting position (0, 0) is an obstacle cell"
    )


def test_mc_be_002_1_s10_given_single_int_obstacle_line_when_parse_then_error(
    tmp_path,
):
    # GIVEN a four-group file with valid 10x10 grid and obstacle section
    #       whose first line is "2" (a single integer, not a coordinate pair)
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n2\n\n0 0 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message "obstacle line must be two integers, got '2'"
    with pytest.raises(
        ValidationError,
        match=re.escape("obstacle line must be two integers, got '2'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s9_given_zero_grid_dims_when_parse_then_error(tmp_path):
    # GIVEN a file whose first data group is the single line "0 0"
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("0 0\n\n0 0 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message
    #      "grid width and height must be positive integers, got (0, 0)"
    with pytest.raises(
        ValidationError,
        match=re.escape("grid width and height must be positive integers, got (0, 0)"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s8_given_three_num_grid_line_when_parse_then_error(tmp_path):
    # GIVEN a file whose first data group is the single line "5 5 5"
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("5 5 5\n\n0 0 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message "grid line must be two positive integers,
    #      got '5 5 5'"
    with pytest.raises(
        ValidationError,
        match=re.escape("grid line must be two positive integers, got '5 5 5'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s7_given_non_int_grid_line_when_parse_then_error(tmp_path):
    # GIVEN a file whose first data group is the single line "a b"
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("a b\n\n0 0 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message "grid line must be two positive integers,
    #      got 'a b'"
    with pytest.raises(
        ValidationError,
        match=re.escape("grid line must be two positive integers, got 'a b'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s6_given_empty_file_when_parse_then_group_count_error(tmp_path):
    # GIVEN a file whose every line is either blank or starts with '#',
    #       so stripping produces zero groups
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("# only a comment\n\n# another comment\n")

    # WHEN the parser processes the file
    # THEN a validation error is raised with message "expected 3 or 4 groups, got 0"
    with pytest.raises(
        ValidationError, match=re.escape("expected 3 or 4 groups, got 0")
    ):
        mission_control._parse(str(input_file))


def test_mc_be_001_1_s5_given_utf8_bom_when_parse_then_same_result(tmp_path):
    # GIVEN a file byte-for-byte identical to the three-group file in S2 except
    #       that it begins with the UTF-8 BOM sequence \xef\xbb\xbf
    input_file = tmp_path / "mission.txt"
    input_file.write_bytes(b"\xef\xbb\xbf10 10\n\n0 0 N\n\nFFRFF\n")

    # WHEN the parser processes the file
    grid, x, y, direction, commands = mission_control._parse(str(input_file))

    # THEN same result as a file without the BOM
    assert grid.width == 10
    assert grid.height == 10
    assert grid.obstacles == set()
    assert x == 0
    assert y == 0
    assert direction == "N"
    assert commands == "FFRFF"


def test_mc_be_001_1_s4_given_whitespace_separators_when_parse_then_same_result(
    tmp_path,
):
    # GIVEN a file identical to the three-group file in S2 except that one or more
    #       group-separator lines contain only spaces or tab characters
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n   \n0 0 N\n\t\nFFRFF\n")

    # WHEN the parser processes the file
    grid, x, y, direction, commands = mission_control._parse(str(input_file))

    # THEN same result as if the separator lines were completely empty
    assert grid.width == 10
    assert grid.height == 10
    assert grid.obstacles == set()
    assert x == 0
    assert y == 0
    assert direction == "N"
    assert commands == "FFRFF"


def test_mc_story_002_s7_given_rover_dir_x_when_cli_then_exact_stderr(tmp_path):
    # GIVEN an input file with valid 10x10 grid, no obstacles, and rover section "0 0 X"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 X\n\nFFF\n")

    # WHEN the simulator is run with that file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", str(input_file)],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line:
    #      "Error: rover direction must be one of N, S, E, W, got 'X'",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip() == (
        "Error: rover direction must be one of N, S, E, W, got 'X'"
    )


def test_mc_story_002_s6_given_nonexistent_file_when_cli_then_exact_stderr():
    # GIVEN the simulator is invoked with a CLI argument 'missions/nonexistent.txt'
    #       that does not exist on the filesystem

    # WHEN the process starts and main() attempts to open the file
    result = subprocess.run(  # nosec B603
        [sys.executable, "src/mission_control.py", "missions/nonexistent.txt"],
        capture_output=True,
        text=True,
    )

    # THEN stderr contains exactly one line:
    #      "Error: input file not found: 'missions/nonexistent.txt'",
    #      stdout is empty, and the process exits with code 1
    assert result.returncode == 1
    assert result.stdout == ""
    assert result.stderr.strip() == (
        "Error: input file not found: 'missions/nonexistent.txt'"
    )


def test_mc_be_002_1_s5_given_nonexistent_file_when_main_then_stderr_exit1(capsys):
    # GIVEN main() is called with a path 'missions/nonexistent.txt' that does not exist
    path = "missions/nonexistent.txt"

    # WHEN main() attempts to open the file
    with pytest.raises(SystemExit) as exc_info:
        mission_control.main(path)

    # THEN a validation error is caught; stderr has the exact line,
    #      stdout is empty, and exit code is 1
    captured = capsys.readouterr()
    assert exc_info.value.code == 1
    assert captured.err.strip() == (
        "Error: input file not found: 'missions/nonexistent.txt'"
    )
    assert captured.out == ""


def test_mc_be_002_1_s13_given_rover_outside_grid_when_parse_then_error(tmp_path):
    # GIVEN a three-group file with 5x5 grid and rover section line "7 7 N"
    #       (position (7, 7) is outside [0, 5) x [0, 5))
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("5 5\n\n7 7 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error is raised with message
    #      "rover starting position (7, 7) is outside the grid (5x5)"
    with pytest.raises(
        ValidationError,
        match=re.escape("rover starting position (7, 7) is outside the grid (5x5)"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s12_given_rover_dir_x_when_parse_then_error(tmp_path):
    # GIVEN a three-group file with valid 10x10 grid and rover section line "0 0 X"
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 X\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error is raised with message
    #      "rover direction must be one of N, S, E, W, got 'X'"
    with pytest.raises(
        ValidationError,
        match=re.escape("rover direction must be one of N, S, E, W, got 'X'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s11_given_rover_line_missing_dir_when_parse_then_error(tmp_path):
    # GIVEN a three-group file with valid 10x10 grid and rover section line "0 0"
    #       (missing the direction character)
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error is raised with message
    #      "rover line must be two integers and a direction, got '0 0'"
    with pytest.raises(
        ValidationError,
        match=re.escape("rover line must be two integers and a direction, got '0 0'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s14_given_non_int_obstacle_tokens_when_parse_then_error(
    tmp_path,
):
    # GIVEN a four-group file with valid 10x10 grid and obstacle section
    #       whose first line is "x y" (two tokens that are not integers)
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\nx y\n\n0 0 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message
    #      "obstacle line must be two integers, got 'x y'"
    with pytest.raises(
        ValidationError,
        match=re.escape("obstacle line must be two integers, got 'x y'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s15_given_non_int_rover_coords_when_parse_then_error(tmp_path):
    # GIVEN a three-group file with valid 10x10 grid and rover section
    #       whose line is "a b N" (coordinate tokens that are not integers)
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\na b N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message
    #      "rover line must be two integers and a direction, got 'a b N'"
    with pytest.raises(
        ValidationError,
        match=re.escape("rover line must be two integers and a direction, got 'a b N'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_001_1_s6_given_indented_comment_when_parse_then_ignores_it(tmp_path):
    # GIVEN a three-group file (10 10 / 0 0 N / FFRFF) with one line "  # note"
    #       (two leading spaces before the #)
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n  # note\n0 0 N\n\nFFRFF\n")

    # WHEN the parser processes the file
    grid, x, y, direction, commands = mission_control._parse(str(input_file))

    # THEN same result as the plain three-group file without that comment line
    assert grid.width == 10
    assert grid.height == 10
    assert grid.obstacles == set()
    assert x == 0
    assert y == 0
    assert direction == "N"
    assert commands == "FFRFF"


def test_mc_be_002_1_s16_given_permission_denied_when_main_then_stderr_exit1(
    tmp_path, capsys, monkeypatch
):
    # GIVEN main() is called with a path 'restricted/mission.txt',
    #       and open('restricted/mission.txt') raises PermissionError
    path = "restricted/mission.txt"

    def _mock_open(p, *args, **kwargs):
        if str(p) == path:
            raise PermissionError(13, "Permission denied")
        raise FileNotFoundError

    monkeypatch.setattr("builtins.open", _mock_open)

    # WHEN main() attempts to open the file
    with pytest.raises(SystemExit) as exc_info:
        mission_control.main(path)

    # THEN stderr contains exactly one line:
    #      "Error: cannot read input file 'restricted/mission.txt': Permission denied",
    #      stdout is empty, and the process exits with code 1
    captured = capsys.readouterr()
    assert exc_info.value.code == 1
    assert captured.err.strip() == (
        "Error: cannot read input file 'restricted/mission.txt': Permission denied"
    )
    assert captured.out == ""


def test_mc_be_002_1_s17_given_path_is_dir_when_main_then_stderr_exit1(
    tmp_path, capsys
):
    # GIVEN main() is called with a path that exists as a directory
    directory = tmp_path / "some" / "directory"
    directory.mkdir(parents=True)
    path = str(directory)

    # WHEN main() attempts to open the file
    with pytest.raises(SystemExit) as exc_info:
        mission_control.main(path)

    # THEN stderr contains exactly one line:
    #      "Error: cannot read input file '<path>': Is a directory",
    #      stdout is empty, and the process exits with code 1
    captured = capsys.readouterr()
    assert exc_info.value.code == 1
    assert captured.err.strip() == (
        f"Error: cannot read input file '{path}': Is a directory"
    )
    assert captured.out == ""


def test_mc_be_002_1_s18_given_non_utf8_file_when_main_then_stderr_exit1(
    tmp_path, capsys
):
    # GIVEN main() is called with a path to a file beginning with bytes \xff\xfe\xff
    #       that cannot be decoded as UTF-8
    binary_file = tmp_path / "binary.txt"
    binary_file.write_bytes(b"\xff\xfe\xff")
    path = str(binary_file)

    # WHEN main() reads the file
    with pytest.raises(SystemExit) as exc_info:
        mission_control.main(path)

    # THEN stderr contains exactly one line:
    #      "Error: input file is not valid UTF-8: '<path>'",
    #      stdout is empty, and the process exits with code 1
    captured = capsys.readouterr()
    assert exc_info.value.code == 1
    assert captured.err.strip() == f"Error: input file is not valid UTF-8: '{path}'"
    assert captured.out == ""


def test_mc_be_002_1_s19_given_grid_group_two_lines_when_parse_then_error(tmp_path):
    # GIVEN a file whose first group contains two lines "5 5" and "2 2" with no
    #       blank-line separator, followed by a valid rover group and commands group
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("5 5\n2 2\n\n0 0 N\n\nFFF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message
    #      "grid line must be two positive integers, got '5 5 2 2'"
    with pytest.raises(
        ValidationError,
        match=re.escape("grid line must be two positive integers, got '5 5 2 2'"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_1_s20_given_cmd_group_two_lines_when_parse_then_error(tmp_path):
    # GIVEN a file with valid grid and rover groups and a command group containing
    #       two lines "FF" and "RF" with no blank-line separator between them
    import re

    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nFF\nRF\n")

    # WHEN the parser processes the file
    # THEN a validation error with message "command string must be a single line"
    with pytest.raises(
        ValidationError,
        match=re.escape("command string must be a single line"),
    ):
        mission_control._parse(str(input_file))


def test_mc_be_002_2_s2_given_valid_file_when_main_then_stdout_exit0(tmp_path, capsys):
    # GIVEN main() is called with a valid three-group file: 10x10 grid,
    #       rover at (0,0,N), commands "RRR"
    input_file = tmp_path / "mission.txt"
    input_file.write_text("10 10\n\n0 0 N\n\nRRR\n")

    # WHEN main() runs
    mission_control.main(str(input_file))

    # THEN stdout receives exactly "0 0 W", stderr receives nothing
    captured = capsys.readouterr()
    assert captured.out.strip() == "0 0 W"
    assert captured.err == ""
