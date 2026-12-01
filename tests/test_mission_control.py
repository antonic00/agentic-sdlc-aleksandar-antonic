"""E2E tests for Mission Control (docs/user-stories/mission-control.md)."""

import mission_control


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
