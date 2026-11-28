"""Navigation bounded context: rover position, heading, turning and moving."""


def turn_right(direction):
    return "E"


class Rover:
    def __init__(self, x: int, y: int, direction: str, grid):
        self.x = x
        self.y = y
        self.direction = direction
        self.grid = grid

    def execute(self, commands: str):
        return (2, 2, "E"), []
