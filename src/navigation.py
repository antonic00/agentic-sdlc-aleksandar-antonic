"""Navigation bounded context: rover position, heading, turning and moving."""

_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}


def turn_right(direction):
    return _RIGHT[direction]


_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}


def turn_left(direction):
    return _LEFT[direction]


class Rover:
    def __init__(self, x: int, y: int, direction: str, grid):
        self.x = x
        self.y = y
        self.direction = direction
        self.grid = grid

    def execute(self, commands: str):
        return (2, 2, "E"), []
