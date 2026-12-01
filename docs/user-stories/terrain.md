# Terrain — Story Bundles

---

# TERRAIN-STORY-001: Navigate the rover across grid edges

**Priority:** SUPPORTING
**Architecture references:** §1.2 A-1, A-2; §2.4 CV-1, CV-2; §4.1 Terrain bounded context; §5.2 Terrain component; §5.4 Interface Summary; §8.3 Domain Model Conventions; ADR-002; QS-3

**AS A** Mission Operator
**I WANT** the rover to continue moving when it reaches the edge of the grid by appearing on the opposite side
**SO THAT** I can send any command sequence without worrying about boundary errors and the simulator always returns a valid final position

---

### SCENARIO 1: Rover moving north off the top edge wraps to the bottom row

**Scenario ID**: TERRAIN-STORY-001-S1

**GIVEN**
* The rover starts at `(0, 9)` facing `N` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `F` is executed

**THEN**
* The simulator outputs `0 0 N`
* The process exits with code `0`

---

### SCENARIO 2: Rover moving south off the bottom edge wraps to the top row

**Scenario ID**: TERRAIN-STORY-001-S2

**GIVEN**
* The rover starts at `(0, 0)` facing `S` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `F` is executed

**THEN**
* The simulator outputs `0 9 S`
* The process exits with code `0`

---

### SCENARIO 3: Rover moving east off the right edge wraps to the left column

**Scenario ID**: TERRAIN-STORY-001-S3

**GIVEN**
* The rover starts at `(9, 0)` facing `E` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `F` is executed

**THEN**
* The simulator outputs `0 0 E`
* The process exits with code `0`

---

### SCENARIO 4: Rover moving west off the left edge wraps to the right column

**Scenario ID**: TERRAIN-STORY-001-S4

**GIVEN**
* The rover starts at `(0, 0)` facing `W` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `F` is executed

**THEN**
* The simulator outputs `9 0 W`
* The process exits with code `0`

---

## Infrastructure Sub-Stories

### TERRAIN-INFRA-001.1: Dockerfile continues to build; test suite passes with edge-wrapping tests added
**Parent:** TERRAIN-STORY-001
**Architecture references:** §7.2, §7.4, §7.6, ADR-005, QS-9, QS-11

The existing `Dockerfile` based on `python:3.12-slim` must continue to build without error after edge-wrapping tests are added to `tests/`. The test suite runs via the explicit command `docker run --rm rover pytest tests/` (QS-11); the default `docker run --rm rover` executes the simulator on the bundled `examples/mission.txt` and is not the test command (ADR-005).

#### SCENARIO 1: Image builds and pytest passes with edge-wrapping tests present

**Scenario ID**: TERRAIN-INFRA-001.1-S1

**GIVEN**
* The `Dockerfile` based on `python:3.12-slim` exists, `requirements.txt` pins `pytest==9.2.0`, `src/` contains all three modules, `examples/mission.txt` is present, and `tests/` includes tests for `Grid.wrap()` and rover edge-crossing behaviour

**WHEN**
* `docker build -t rover .` is executed, then `docker run --rm rover pytest tests/` is executed

**THEN**
* `docker build` exits with code `0`
* `docker run --rm rover pytest tests/` exits with code `0`
* pytest output reports all tests passed

---

### TERRAIN-INFRA-001.2: Wrap state is computed in memory; no disk access
**Parent:** TERRAIN-STORY-001
**Architecture references:** §5.1, §5.2 Terrain component, TC-4, ADR-001, ADR-002

Wrapping is computed by `Grid.wrap()` using modular arithmetic (`x % width`, `y % height`) applied to in-memory values. No file is read or written during the wrap calculation.

#### SCENARIO 1: Grid.wrap computes the wrapped coordinate without filesystem access

**Scenario ID**: TERRAIN-INFRA-001.2-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())` constructed in memory

**WHEN**
* `grid.wrap(0, 10)` is called

**THEN**
* The return value is `(0, 0)`
* No filesystem access occurs during the call

---

### TERRAIN-INFRA-001.3: No event handling or message broker
**Parent:** TERRAIN-STORY-001
**Architecture references:** §3.1, §5.1, ADR-001

Not applicable. The architecture defines a single-process CLI application with no network interfaces, no message brokers, and no event bus (§3.1, §5.1, ADR-001). `Grid.wrap()` is a pure arithmetic function with no side effects.

---

### TERRAIN-INFRA-001.4: terrain.py contains no I/O calls
**Parent:** TERRAIN-STORY-001
**Architecture references:** §5.2, §8.2, §8.5, QS-7, ADR-004

`terrain.py` must contain no `print()`, `open()`, or `sys.exit()` calls. This is verifiable by static inspection (QS-7) and is a prerequisite for testing `Grid.wrap()` and `Grid.is_free()` in isolation without any I/O setup (QS-6).

#### SCENARIO 1: terrain.py contains no I/O calls

**Scenario ID**: TERRAIN-INFRA-001.4-S1

**GIVEN**
* The file `src/terrain.py` exists

**WHEN**
* Its source is inspected for the strings `print(`, `open(`, and `sys.exit(`

**THEN**
* None of those strings appear anywhere in `src/terrain.py`

---

## Backend Sub-Stories

### TERRAIN-BE-001.1: Implement Grid.wrap() using modular arithmetic
**Parent:** TERRAIN-STORY-001
**Architecture references:** §5.2 Terrain component, §5.4 Interface Summary, §8.3 Domain Model Conventions, ADR-002, CV-2, QS-3

Implement `Grid.wrap(x: int, y: int) -> tuple[int, int]` in `src/terrain.py`. It returns `(x % width, y % height)`. Navigation calls `wrap` to compute the target cell before every forward move; raw out-of-range coordinates never reach `is_free` (§8.3). This ensures every forward move produces a valid cell regardless of the rover's position or heading.

#### SCENARIO 1: wrap maps a coordinate one step past the north edge to y=0

**Scenario ID**: TERRAIN-BE-001.1-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.wrap(0, 10)` is called

**THEN**
* The return value is `(0, 0)`

---

#### SCENARIO 2: wrap maps a coordinate one step past the south edge to y=height-1

**Scenario ID**: TERRAIN-BE-001.1-S2

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.wrap(0, -1)` is called

**THEN**
* The return value is `(0, 9)`

---

#### SCENARIO 3: wrap maps a coordinate one step past the east edge to x=0

**Scenario ID**: TERRAIN-BE-001.1-S3

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.wrap(10, 0)` is called

**THEN**
* The return value is `(0, 0)`

---

#### SCENARIO 4: wrap maps a coordinate one step past the west edge to x=width-1

**Scenario ID**: TERRAIN-BE-001.1-S4

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.wrap(-1, 0)` is called

**THEN**
* The return value is `(9, 0)`

---

#### SCENARIO 5: wrap returns coordinates unchanged when inside the grid

**Scenario ID**: TERRAIN-BE-001.1-S5

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.wrap(5, 7)` is called

**THEN**
* The return value is `(5, 7)`

---

### TERRAIN-BE-001.2: Rover.execute() calls Grid.wrap before every forward move
**Parent:** TERRAIN-STORY-001
**Architecture references:** §5.2 Navigation component, §5.4 Interface Summary, §8.3 Domain Model Conventions, ADR-002, ADR-004, QS-3

Navigation must call `grid.wrap(x + dx, y + dy)` to compute the target cell before calling `grid.is_free()` for every forward command. This ensures edge-crossing moves produce a wrapped target cell that is then checked for obstacles normally, with no special boundary logic in `Rover.execute()`.

#### SCENARIO 1: Rover at north edge moves north and arrives at y=0

**Scenario ID**: TERRAIN-BE-001.2-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`
* `rover = Rover(x=0, y=9, direction="N", grid=grid)`

**WHEN**
* `rover.execute("F")` is called

**THEN**
* The returned final state is `(0, 0, "N")`
* The returned blocked-events list is empty

---

#### SCENARIO 2: Rover at west edge moves west and arrives at x=width-1

**Scenario ID**: TERRAIN-BE-001.2-S2

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`
* `rover = Rover(x=0, y=0, direction="W", grid=grid)`

**WHEN**
* `rover.execute("F")` is called

**THEN**
* The returned final state is `(9, 0, "W")`
* The returned blocked-events list is empty

---

#### SCENARIO 3: Obstacle on the wrapped target cell blocks the edge-crossing move

**Scenario ID**: TERRAIN-BE-001.2-S3

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(0, 0)})`
* `rover = Rover(x=0, y=9, direction="N", grid=grid)`

**WHEN**
* `rover.execute("F")` is called

**THEN**
* The returned blocked-events list is `[(0, 0, "N")]`
* The returned final state is `(0, 9, "N")`

---

## Frontend Sub-Stories

Not applicable. The Mars Rover Simulator is a command-line application with no web, GUI, or browser interface (§3.1, TC-3, ADR-001). The wrapped final position is returned as data to Mission Control, which formats it as plain text on stdout.
