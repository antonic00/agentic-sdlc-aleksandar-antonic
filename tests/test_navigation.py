"""Tests for the Navigation bounded context (docs/user-stories/navigation.md)."""

from navigation import Rover, turn_left, turn_right
from terrain import Grid


def test_nav_be_001_1_s1_given_north_when_turn_right_then_east():
    # GIVEN the current direction is "N"
    direction = "N"

    # WHEN turn_right is called
    result = turn_right(direction)

    # THEN the new direction is "E"
    assert result == "E"


def test_nav_be_001_1_s2_given_north_when_four_right_turns_then_full_cycle():
    # GIVEN starting direction "N"
    direction = "N"

    # WHEN turn_right is applied four times in sequence
    after_first = turn_right(direction)
    after_second = turn_right(after_first)
    after_third = turn_right(after_second)
    after_fourth = turn_right(after_third)

    # THEN each intermediate result matches E, S, W, N in that order
    assert after_first == "E"
    assert after_second == "S"
    assert after_third == "W"
    assert after_fourth == "N"


def test_nav_be_001_1_s3_given_north_when_turn_left_then_west():
    # GIVEN the current direction is "N"
    direction = "N"

    # WHEN turn_left is called
    result = turn_left(direction)

    # THEN the return value is "W"
    assert result == "W"


def test_nav_be_001_1_s4_given_north_when_four_left_turns_then_full_cycle():
    # GIVEN starting direction "N"
    direction = "N"

    # WHEN turn_left is applied four times in sequence
    after_first = turn_left(direction)
    after_second = turn_left(after_first)
    after_third = turn_left(after_second)
    after_fourth = turn_left(after_third)

    # THEN each intermediate result matches W, S, E, N in that order
    assert after_first == "W"
    assert after_second == "S"
    assert after_third == "E"
    assert after_fourth == "N"


def test_nav_be_001_2_s1_given_empty_obstacles_when_is_free_then_true():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.is_free(3, 5) is called
    result = grid.is_free(3, 5)

    # THEN the return value is True
    assert result is True


def test_nav_be_001_2_s2_given_inside_grid_when_wrap_then_unchanged():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(3, 5) is called
    result = grid.wrap(3, 5)

    # THEN the return value is (3, 5)
    assert result == (3, 5)


def test_nav_be_001_3_s1_given_at_origin_facing_n_when_execute_f_then_moves_north():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set()), rover at (0, 0, "N")
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("F") is called
    final_state, blocked = rover.execute("F")

    # THEN the returned final state is (0, 1, "N") and blocked list is empty
    assert final_state == (0, 1, "N")
    assert blocked == []


def test_nav_be_001_3_s2_given_at_origin_facing_n_when_execute_ffrff_then_2_2_e():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set()), rover at (0, 0, "N")
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("FFRFF") is called
    final_state, blocked = rover.execute("FFRFF")

    # THEN the returned final state is (2, 2, "E") and blocked list is empty
    assert final_state == (2, 2, "E")
    assert blocked == []


def test_nav_be_001_3_s3_given_at_origin_facing_n_when_execute_rrr_then_west():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set()), rover at (0, 0, "N")
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("RRR") is called
    final_state, blocked = rover.execute("RRR")

    # THEN the returned final state is (0, 0, "W") and blocked list is empty
    assert final_state == (0, 0, "W")
    assert blocked == []


def test_nav_be_001_3_s4_given_at_origin_facing_n_when_execute_l_then_west():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set()), rover at (0, 0, "N")
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("L") is called
    final_state, blocked = rover.execute("L")

    # THEN the returned final state is (0, 0, "W") and blocked list is empty
    assert final_state == (0, 0, "W")
    assert blocked == []


def test_nav_infra_001_2_s1_given_in_memory_grid_rover_when_execute_ffrff_then_state():
    # GIVEN a Grid and Rover constructed in memory, no filesystem access
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN execute is called with "FFRFF"
    final_state, blocked = rover.execute("FFRFF")

    # THEN the final state is (2, 2, "E") and blocked list is empty
    assert final_state == (2, 2, "E")
    assert blocked == []


def test_nav_be_002_2_s1_given_obstacle_ahead_when_execute_f_then_blocked_no_move():
    # GIVEN grid = Grid(width=10, height=10, obstacles={(0, 2)}),
    #       rover = Rover(x=0, y=1, direction="N", grid=grid)
    grid = Grid(width=10, height=10, obstacles={(0, 2)})
    rover = Rover(x=0, y=1, direction="N", grid=grid)

    # WHEN rover.execute("F") is called
    final_state, blocked = rover.execute("F")

    # THEN blocked-events list is [(0, 2, "N")] and final state is (0, 1, "N")
    assert blocked == [(0, 2, "N")]
    assert final_state == (0, 1, "N")


def test_nav_be_002_2_s2_given_obstacle_at_y2_when_execute_fff_then_two_events():
    # GIVEN grid = Grid(width=10, height=10, obstacles={(0, 2)}),
    #       rover = Rover(x=0, y=0, direction="N", grid=grid)
    grid = Grid(width=10, height=10, obstacles={(0, 2)})
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("FFF") is called
    final_state, blocked = rover.execute("FFF")

    # THEN blocked list is [(0,2,"N"),(0,2,"N")] and final state is (0, 1, "N")
    assert blocked == [(0, 2, "N"), (0, 2, "N")]
    assert final_state == (0, 1, "N")


def test_nav_be_002_2_s3_given_obstacle_at_y1_when_execute_frf_then_continues():
    # GIVEN grid = Grid(width=10, height=10, obstacles={(0, 1)}),
    #       rover = Rover(x=0, y=0, direction="N", grid=grid)
    grid = Grid(width=10, height=10, obstacles={(0, 1)})
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN rover.execute("FRF") is called
    final_state, blocked = rover.execute("FRF")

    # THEN blocked list is [(0, 1, "N")] and final state is (1, 0, "E")
    assert blocked == [(0, 1, "N")]
    assert final_state == (1, 0, "E")


def test_terrain_be_001_2_s1_given_rover_at_north_edge_when_f_then_wraps_to_y0():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    #       rover = Rover(x=0, y=9, direction="N", grid=grid)
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=9, direction="N", grid=grid)

    # WHEN rover.execute("F") is called
    final_state, blocked = rover.execute("F")

    # THEN the returned final state is (0, 0, "N") and blocked list is empty
    assert final_state == (0, 0, "N")
    assert blocked == []


def test_terrain_be_001_2_s2_given_rover_at_west_edge_when_f_then_wraps_to_x9():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    #       rover = Rover(x=0, y=0, direction="W", grid=grid)
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="W", grid=grid)

    # WHEN rover.execute("F") is called
    final_state, blocked = rover.execute("F")

    # THEN the returned final state is (9, 0, "W") and blocked list is empty
    assert final_state == (9, 0, "W")
    assert blocked == []


def test_terrain_be_001_2_s3_given_obstacle_on_wrapped_target_when_f_then_blocked():
    # GIVEN grid = Grid(width=10, height=10, obstacles={(0, 0)})
    #       rover = Rover(x=0, y=9, direction="N", grid=grid)
    grid = Grid(width=10, height=10, obstacles={(0, 0)})
    rover = Rover(x=0, y=9, direction="N", grid=grid)

    # WHEN rover.execute("F") is called
    final_state, blocked = rover.execute("F")

    # THEN blocked list is [(0, 0, "N")] and final state is (0, 9, "N")
    assert blocked == [(0, 0, "N")]
    assert final_state == (0, 9, "N")
