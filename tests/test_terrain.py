"""Tests for the Terrain bounded context (docs/user-stories/navigation.md)."""

from terrain import Grid


def test_nav_be_002_1_s1_given_obstacle_cell_when_is_free_then_false():
    # GIVEN grid = Grid(width=10, height=10, obstacles={(2, 4), (3, 7)})
    grid = Grid(width=10, height=10, obstacles={(2, 4), (3, 7)})

    # WHEN grid.is_free(2, 4) is called
    result = grid.is_free(2, 4)

    # THEN the return value is False
    assert result is False


def test_nav_be_002_1_s2_given_adjacent_to_obstacle_when_is_free_then_true():
    # GIVEN grid = Grid(width=10, height=10, obstacles={(2, 4)})
    grid = Grid(width=10, height=10, obstacles={(2, 4)})

    # WHEN grid.is_free(2, 5) is called
    result = grid.is_free(2, 5)

    # THEN the return value is True
    assert result is True
