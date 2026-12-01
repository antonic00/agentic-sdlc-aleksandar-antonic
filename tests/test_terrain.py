"""Tests for the Terrain bounded context (docs/user-stories/terrain.md)."""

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


def test_terrain_be_001_1_s1_given_10x10_when_wrap_0_10_then_0_0():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(0, 10) is called
    result = grid.wrap(0, 10)

    # THEN the return value is (0, 0)
    assert result == (0, 0)


def test_terrain_be_001_1_s2_given_10x10_when_wrap_0_neg1_then_0_9():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(0, -1) is called
    result = grid.wrap(0, -1)

    # THEN the return value is (0, 9)
    assert result == (0, 9)


def test_terrain_be_001_1_s3_given_10x10_when_wrap_10_0_then_0_0():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(10, 0) is called
    result = grid.wrap(10, 0)

    # THEN the return value is (0, 0)
    assert result == (0, 0)


def test_terrain_be_001_1_s4_given_10x10_when_wrap_neg1_0_then_9_0():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(-1, 0) is called
    result = grid.wrap(-1, 0)

    # THEN the return value is (9, 0)
    assert result == (9, 0)


def test_terrain_be_001_1_s5_given_10x10_when_wrap_5_7_then_5_7():
    # GIVEN grid = Grid(width=10, height=10, obstacles=set())
    grid = Grid(width=10, height=10, obstacles=set())

    # WHEN grid.wrap(5, 7) is called
    result = grid.wrap(5, 7)

    # THEN the return value is (5, 7)
    assert result == (5, 7)
