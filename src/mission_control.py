"""Mission Control: parse an input file, run the simulation, print the result."""

from navigation import Rover
from terrain import Grid


def _parse(path: str):
    with open(path) as f:
        raw = f.read()

    # Split into groups separated by blank lines
    groups = [g.strip() for g in raw.split("\n\n") if g.strip()]

    # Three-group form: grid, rover start, commands
    width_str, height_str = groups[0].split()
    width, height = int(width_str), int(height_str)

    rover_parts = groups[1].split()
    x, y, direction = int(rover_parts[0]), int(rover_parts[1]), rover_parts[2]

    commands = groups[2].strip()

    grid = Grid(width=width, height=height, obstacles=set())
    return grid, x, y, direction, commands


def main(path: str) -> None:
    grid, x, y, direction, commands = _parse(path)
    rover = Rover(x=x, y=y, direction=direction, grid=grid)
    (fx, fy, fd), _blocked = rover.execute(commands)
    print(f"{fx} {fy} {fd}")
