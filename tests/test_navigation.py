"""Tests for the Navigation bounded context (docs/user-stories/navigation.md)."""

from navigation import turn_right


def test_nav_be_001_1_s1_given_north_when_turn_right_then_east():
    # GIVEN the current direction is "N"
    direction = "N"

    # WHEN turn_right is called
    result = turn_right(direction)

    # THEN the new direction is "E"
    assert result == "E"
