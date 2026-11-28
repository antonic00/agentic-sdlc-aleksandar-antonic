"""Terrain bounded context: grid dimensions and obstacle positions."""


class Grid:
    def __init__(self, width: int, height: int, obstacles: set):
        self.width = width
        self.height = height
        self.obstacles = obstacles

    def is_free(self, x: int, y: int) -> bool:
        return True

    def wrap(self, x: int, y: int) -> tuple:
        return (x, y)
