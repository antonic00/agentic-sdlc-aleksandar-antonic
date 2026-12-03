"""Mission Control: parse an input file, run the simulation, print the result."""

import sys

from navigation import Rover
from terrain import Grid


class ValidationError(Exception):
    """Raised when the input file contains invalid data."""


def _parse(path: str):
    with open(path, encoding="utf-8-sig") as f:
        raw = f.read()

    # Strip comment lines and normalise whitespace-only lines to empty,
    # then split into groups separated by blank lines
    lines = []
    for line in raw.splitlines():
        if line.lstrip().startswith("#"):
            continue
        lines.append("" if line.strip() == "" else line)
    stripped = "\n".join(lines)
    groups = [g.strip() for g in stripped.split("\n\n") if g.strip()]

    if len(groups) not in {3, 4}:
        raise ValidationError(f"expected 3 or 4 groups, got {len(groups)}")

    grid_line = groups[0]
    _parts = grid_line.split()
    if len(_parts) != 2:
        raise ValidationError(
            f"grid line must be two positive integers, got '{' '.join(_parts)}'"
        )
    try:
        width, height = int(_parts[0]), int(_parts[1])
    except ValueError as err:
        raise ValidationError(
            f"grid line must be two positive integers, got '{' '.join(_parts)}'"
        ) from err
    if width <= 0 or height <= 0:
        raise ValidationError(
            f"grid width and height must be positive integers, got ({width}, {height})"
        )

    if len(groups) == 4:
        # Four-group form: grid, obstacles, rover start, commands
        obstacles = set()
        for line in groups[1].splitlines():
            obs_parts = line.split()
            if len(obs_parts) != 2:
                raise ValidationError(
                    f"obstacle line must be two integers, got '{line}'"
                )
            try:
                ox, oy = int(obs_parts[0]), int(obs_parts[1])
            except ValueError as err:
                raise ValidationError(
                    f"obstacle line must be two integers, got '{line}'"
                ) from err
            if not (0 <= ox < width and 0 <= oy < height):
                raise ValidationError(
                    f"obstacle coordinate ({ox}, {oy}) is outside the grid "
                    f"({width}x{height})"
                )
            obstacles.add((ox, oy))
        rover_parts = groups[2].split()
        commands = groups[3].strip()
    else:
        # Three-group form: grid, rover start, commands
        obstacles = set()
        rover_parts = groups[1].split()
        commands = groups[2].strip()

    if len(rover_parts) != 3:
        rover_line = " ".join(rover_parts)
        raise ValidationError(
            f"rover line must be two integers and a direction, got '{rover_line}'"
        )
    rover_line = " ".join(rover_parts)
    try:
        x, y = int(rover_parts[0]), int(rover_parts[1])
    except ValueError as err:
        raise ValidationError(
            f"rover line must be two integers and a direction, got '{rover_line}'"
        ) from err
    direction = rover_parts[2]
    if direction not in {"N", "S", "E", "W"}:
        raise ValidationError(
            f"rover direction must be one of N, S, E, W, got '{direction}'"
        )
    if not (0 <= x < width and 0 <= y < height):
        raise ValidationError(
            f"rover starting position ({x}, {y}) is outside the grid ({width}x{height})"
        )
    if (x, y) in obstacles:
        raise ValidationError(f"rover starting position ({x}, {y}) is an obstacle cell")
    if "\n" in commands:
        raise ValidationError("command string must be a single line")
    for ch in commands:
        if ch not in {"F", "R", "L"}:
            raise ValidationError(f"unknown command character '{ch}' in command string")
    grid = Grid(width=width, height=height, obstacles=obstacles)
    return grid, x, y, direction, commands


def main(path: str) -> None:
    try:
        grid, x, y, direction, commands = _parse(path)
    except FileNotFoundError:
        print(f"Error: input file not found: '{path}'", file=sys.stderr)
        sys.exit(1)
    except (PermissionError, IsADirectoryError) as exc:
        print(
            f"Error: cannot read input file '{path}': {exc.strerror}",
            file=sys.stderr,
        )
        sys.exit(1)
    except UnicodeDecodeError:
        print(f"Error: input file is not valid UTF-8: '{path}'", file=sys.stderr)
        sys.exit(1)
    except ValidationError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        sys.exit(1)
    rover = Rover(x=x, y=y, direction=direction, grid=grid)
    (fx, fy, fd), blocked = rover.execute(commands)
    for bx, by, bd in blocked:
        print(f"BLOCKED {bx} {by} {bd}")
    print(f"{fx} {fy} {fd}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Error: no input file argument provided", file=sys.stderr)
        sys.exit(1)
    main(sys.argv[1])
