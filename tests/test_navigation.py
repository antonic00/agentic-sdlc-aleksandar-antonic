"""Tests for the Navigation bounded context (docs/user-stories/navigation.md)."""

from navigation import Rover, turn_right
from terrain import Grid


def test_nav_be_001_1_s1_given_north_when_turn_right_then_east():
    # GIVEN the current direction is "N"
    direction = "N"

    # WHEN turn_right is called
    result = turn_right(direction)

    # THEN the new direction is "E"
    assert result == "E"


def test_nav_infra_001_2_s1_given_in_memory_grid_rover_when_execute_ffrff_then_state():
    # GIVEN a Grid and Rover constructed in memory, no filesystem access
    grid = Grid(width=10, height=10, obstacles=set())
    rover = Rover(x=0, y=0, direction="N", grid=grid)

    # WHEN execute is called with "FFRFF"
    final_state, blocked = rover.execute("FFRFF")

    # THEN the final state is (2, 2, "E") and blocked list is empty
    assert final_state == (2, 2, "E")
    assert blocked == []
