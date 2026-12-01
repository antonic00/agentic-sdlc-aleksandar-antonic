"""Navigation bounded context: rover position, heading, turning and moving."""

_RIGHT = {"N": "E", "E": "S", "S": "W", "W": "N"}


def turn_right(direction):
    return _RIGHT[direction]


_LEFT = {"N": "W", "W": "S", "S": "E", "E": "N"}


def turn_left(direction):
    return _LEFT[direction]


_DELTA = {"N": (0, 1), "E": (1, 0), "S": (0, -1), "W": (-1, 0)}


class Rover:
    def __init__(self, x: int, y: int, direction: str, grid):
        self.x = x
        self.y = y
        self.direction = direction
        self.grid = grid

    def execute(self, commands: str):
        blocked = []
        for cmd in commands:
            if cmd == "R":
                self.direction = turn_right(self.direction)
            elif cmd == "L":
                self.direction = turn_left(self.direction)
            elif cmd == "F":
                dx, dy = _DELTA[self.direction]
                tx, ty = self.grid.wrap(self.x + dx, self.y + dy)
                if self.grid.is_free(tx, ty):
                    self.x, self.y = tx, ty
                else:
                    blocked.append((tx, ty, self.direction))
        return (self.x, self.y, self.direction), blocked
