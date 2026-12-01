# Navigation — Story Bundles

---

# NAV-STORY-001: Move the rover on an obstacle-free grid

**Priority:** CORE
**Architecture references:** §1.2 R-1, R-3, R-5; §4.1 Navigation bounded context; §5.2 Navigation component; §5.4 Interface Summary; §8.3 Domain Model Conventions; ADR-004; QS-1, QS-4, QS-5

**AS A** Mission Operator
**I WANT** to send the rover a sequence of move and turn commands on a grid with no obstacles
**SO THAT** I receive the rover's correct final position and heading after all commands have been executed

---

### SCENARIO 1: Move forward increases y when facing North

**Scenario ID**: NAV-STORY-001-S1

**GIVEN**
* The rover starts at position `(0, 0)` facing `N` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `F` is executed

**THEN**
* The simulator outputs `0 1 N`

---

### SCENARIO 2: Move forward and turn right produces correct final state

**Scenario ID**: NAV-STORY-001-S2

**GIVEN**
* The rover starts at position `(0, 0)` facing `N` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `FFRFF` is executed

**THEN**
* The simulator outputs `2 2 E`
* No `BLOCKED` lines appear in the output

---

### SCENARIO 3: Three right turns end facing West

**Scenario ID**: NAV-STORY-001-S3

**GIVEN**
* The rover starts at position `(0, 0)` facing `N` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `RRR` is executed

**THEN**
* The simulator outputs `0 0 W`

---

### SCENARIO 4: Turn left changes heading counter-clockwise

**Scenario ID**: NAV-STORY-001-S4

**GIVEN**
* The rover starts at position `(0, 0)` facing `N` on a 10×10 obstacle-free grid

**WHEN**
* The command sequence `L` is executed

**THEN**
* The simulator outputs `0 0 W`

---

## Infrastructure Sub-Stories

### NAV-INFRA-001.1: Dockerfile builds; default CMD runs the simulator; test suite runs explicitly
**Parent:** NAV-STORY-001
**Architecture references:** §7.2, §7.3, §7.4, §7.6, ADR-005, QS-9, QS-11

Create a `Dockerfile` based on `python:3.12-slim` (§7.2). It sets `WORKDIR /app` and `ENV PYTHONPATH=/app/src`, copies `requirements.txt` (pinning `pytest==9.2.0`, §7.6) and installs it, then copies `src/`, `tests/`, and `examples/`. The default `CMD` is `["python", "src/mission_control.py", "examples/mission.txt"]` (ADR-005); it runs the simulator on the bundled example file. No host files need to be mounted for the default run. The test suite is not the default; it runs only when invoked explicitly via `docker run --rm rover pytest tests/` (QS-11).

#### SCENARIO 1: Image builds without error

**Scenario ID**: NAV-INFRA-001.1-S1

**GIVEN**
* The workspace contains a `Dockerfile` with base image `python:3.12-slim`, a `requirements.txt` pinning `pytest==9.2.0`, `src/navigation.py`, `src/terrain.py`, `src/mission_control.py`, `examples/mission.txt`, and a `tests/` directory with at least one test

**WHEN**
* `docker build -t rover .` is executed on a machine with only Git and Docker installed

**THEN**
* The command exits with code `0`
* An image tagged `rover` is present in the local Docker daemon

---

#### SCENARIO 2: Explicit test command runs the full pytest suite

**Scenario ID**: NAV-INFRA-001.1-S2

**GIVEN**
* The `rover` image has been built successfully
* `tests/` contains passing pytest tests for `Rover` and `Grid`

**WHEN**
* `docker run --rm rover pytest tests/` is executed

**THEN**
* The command exits with code `0`
* pytest output reports all tests passed

---

#### SCENARIO 3: Repository contains the three portability files required by §7.6

**Scenario ID**: NAV-INFRA-001.1-S3

**GIVEN**
* The repository has been cloned from version control

**WHEN**
* The root of the repository is inspected for `.dockerignore`, `.gitattributes`, and `requirements.txt`

**THEN**
* `.dockerignore` exists and excludes `.git` from the build context
* `.gitattributes` contains the line `* text=auto eol=lf`
* `requirements.txt` contains exactly `pytest==9.2.0` and no other packages

---

### NAV-INFRA-001.2: All simulation state is held in memory for one run
**Parent:** NAV-STORY-001
**Architecture references:** §5.1, TC-4, ADR-001

The rover's position and heading are stored in a `Rover` instance in memory. No file is written and no database is consulted during command execution. The only input is the data passed to the constructor and `execute()`; the only output is the return value of `execute()`.

#### SCENARIO 1: Rover executes commands using only in-memory state

**Scenario ID**: NAV-INFRA-001.2-S1

**GIVEN**
* A `Grid(width=10, height=10, obstacles=set())` instance constructed in memory
* A `Rover(x=0, y=0, direction="N", grid=grid)` instance constructed in memory

**WHEN**
* `rover.execute("FFRFF")` is called

**THEN**
* The call returns without touching the filesystem or any external resource
* The returned final state is position `(2, 2)` facing `"E"`
* The returned blocked-events list is empty

---

### NAV-INFRA-001.3: No event handling or message broker
**Parent:** NAV-STORY-001
**Architecture references:** §3.1, §5.1, ADR-001

Not applicable. The architecture defines a single-process CLI application with no network interfaces, no message brokers, and no event bus (§3.1, §5.1, ADR-001). `Rover.execute()` returns blocked events as a plain Python list; no publish/subscribe mechanism exists.

---

### NAV-INFRA-001.4: navigation.py contains no I/O calls
**Parent:** NAV-STORY-001
**Architecture references:** §5.2, §8.2, §8.5, QS-7, ADR-004

`navigation.py` must contain no `print()`, `open()`, or `sys.exit()` calls. All stdout/stderr output and exit codes are the sole responsibility of Mission Control (§5.2, §8.2). This constraint is verifiable by static inspection and is a prerequisite for unit-testing Navigation without any I/O setup (QS-5).

#### SCENARIO 1: navigation.py contains no I/O calls

**Scenario ID**: NAV-INFRA-001.4-S1

**GIVEN**
* The file `src/navigation.py` exists

**WHEN**
* Its source is inspected for the strings `print(`, `open(`, and `sys.exit(`

**THEN**
* None of those strings appear anywhere in `src/navigation.py`

---

## Backend Sub-Stories

### NAV-BE-001.1: Implement the Direction type with 90° left and right turns
**Parent:** NAV-STORY-001
**Architecture references:** §5.2 Navigation component, §8.3 Domain Model Conventions, ADR-004, DC-1, DC-2

Implement `Direction` in `src/navigation.py`. Given a current direction string (`"N"`, `"S"`, `"E"`, `"W"`), `turn_right(direction)` and `turn_left(direction)` each return the new direction string after a 90° rotation. Valid directions are exactly `N`, `S`, `E`, `W` (DC-1).

#### SCENARIO 1: Turn right from North yields East

**Scenario ID**: NAV-BE-001.1-S1

**GIVEN**
* The current direction is `"N"`

**WHEN**
* `turn_right("N")` is called

**THEN**
* The return value is `"E"`

---

#### SCENARIO 2: Full right-turn cycle returns to original direction

**Scenario ID**: NAV-BE-001.1-S2

**GIVEN**
* Starting direction `"N"`

**WHEN**
* `turn_right` is applied four times in sequence: N → E → S → W → N

**THEN**
* Each intermediate result matches `"E"`, `"S"`, `"W"`, `"N"` in that order

---

#### SCENARIO 3: Turn left from North yields West

**Scenario ID**: NAV-BE-001.1-S3

**GIVEN**
* The current direction is `"N"`

**WHEN**
* `turn_left("N")` is called

**THEN**
* The return value is `"W"`

---

#### SCENARIO 4: Full left-turn cycle returns to original direction

**Scenario ID**: NAV-BE-001.1-S4

**GIVEN**
* Starting direction `"N"`

**WHEN**
* `turn_left` is applied four times in sequence: N → W → S → E → N

**THEN**
* Each intermediate result matches `"W"`, `"S"`, `"E"`, `"N"` in that order

---

### NAV-BE-001.2: Implement the Grid class with is_free and wrap
**Parent:** NAV-STORY-001
**Architecture references:** §5.2 Terrain component, §5.4 Interface Summary, ADR-004, R-2, TC-1, QS-6

Implement `Grid` in `src/terrain.py`. The constructor accepts `width: int`, `height: int`, and `obstacles: set[tuple[int, int]]`. It exposes `is_free(x, y) -> bool` (returns `True` when `(x, y)` is not an obstacle) and `wrap(x, y) -> tuple[int, int]` (applies `x % width`, `y % height`). Navigation calls `wrap` to compute the target cell before calling `is_free`; raw out-of-range coordinates never reach `is_free` (§8.3).

#### SCENARIO 1: is_free returns True for a cell not in the obstacle set

**Scenario ID**: NAV-BE-001.2-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.is_free(3, 5)` is called

**THEN**
* The return value is `True`

---

#### SCENARIO 2: wrap returns coordinates unchanged when inside the grid

**Scenario ID**: NAV-BE-001.2-S2

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`

**WHEN**
* `grid.wrap(3, 5)` is called

**THEN**
* The return value is `(3, 5)`

---

### NAV-BE-001.3: Implement Rover.execute() for forward moves and turns on a clear grid
**Parent:** NAV-STORY-001
**Architecture references:** §5.2 Navigation component, §5.4 Interface Summary, §6.1 Runtime Scenario, §8.3 Domain Model Conventions, ADR-004, R-1, R-3, R-5, QS-1, QS-4, QS-5

Implement `Rover` in `src/navigation.py`. The constructor accepts `x: int`, `y: int`, `direction: str`, and `grid: Grid`. `execute(commands: str) -> tuple[tuple[int,int,str], list]` iterates over the command string character by character:

- `"R"`: call `turn_right(direction)`, update heading, do not move
- `"L"`: call `turn_left(direction)`, update heading, do not move
- `"F"`: compute target cell via `grid.wrap(x + dx, y + dy)` for the current heading; call `grid.is_free(target_x, target_y)`; if free, update position

Returns `((final_x, final_y, final_direction), blocked_events)`. On an obstacle-free grid, `blocked_events` is always empty.

#### SCENARIO 1: Single F command moves rover one cell north

**Scenario ID**: NAV-BE-001.3-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("F")` is called

**THEN**
* The returned final state is `(0, 1, "N")`
* The returned blocked-events list is empty

---

#### SCENARIO 2: FFRFF produces final state (2, 2, E)

**Scenario ID**: NAV-BE-001.3-S2

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("FFRFF")` is called

**THEN**
* The returned final state is `(2, 2, "E")`
* The returned blocked-events list is empty

---

#### SCENARIO 3: RRR produces final heading West

**Scenario ID**: NAV-BE-001.3-S3

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("RRR")` is called

**THEN**
* The returned final state is `(0, 0, "W")`
* The returned blocked-events list is empty

---

#### SCENARIO 4: L command turns the rover left without moving

**Scenario ID**: NAV-BE-001.3-S4

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles=set())`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("L")` is called

**THEN**
* The returned final state is `(0, 0, "W")`
* The returned blocked-events list is empty

---

## Frontend Sub-Stories

Not applicable. The Mars Rover Simulator is a command-line application with no web, GUI, or browser interface (§3.1, TC-3, ADR-001). The rover's position is returned as data to Mission Control, which formats it as plain text on stdout.

---

# NAV-STORY-002: Navigate the rover around obstacles

**Priority:** CORE
**Architecture references:** §1.2 R-2, R-4, A-3; §4.1 Navigation bounded context; §4.5 Output Format; §5.2 Navigation and Terrain components; §5.4 Interface Summary; §6.2 Runtime Scenario; §8.3 Domain Model Conventions; ADR-003; ADR-004; DC-3; QS-2

**AS A** Mission Operator
**I WANT** the rover to skip any forward command that would land it on an obstacle and report each blocked position
**SO THAT** I can see the full effect of my command sequence and know exactly which moves were blocked

---

### SCENARIO 1: One blocked move is reported and the rover stays put

**Scenario ID**: NAV-STORY-002-S1

**GIVEN**
* The rover starts at `(0, 0)` facing `N` on a 10×10 grid with an obstacle at `(0, 2)`

**WHEN**
* The command sequence `FF` is executed

**THEN**
* The simulator outputs exactly:
  ```
  BLOCKED 0 2 N
  0 1 N
  ```

---

### SCENARIO 2: Two consecutive blocked moves both produce BLOCKED lines

**Scenario ID**: NAV-STORY-002-S2

**GIVEN**
* The rover starts at `(0, 0)` facing `N` on a 10×10 grid with an obstacle at `(0, 2)`

**WHEN**
* The command sequence `FFF` is executed

**THEN**
* The simulator outputs exactly:
  ```
  BLOCKED 0 2 N
  BLOCKED 0 2 N
  0 1 N
  ```

---

### SCENARIO 3: Blocked move does not change the rover's position

**Scenario ID**: NAV-STORY-002-S3

**GIVEN**
* The rover starts at `(0, 1)` facing `N` on a 10×10 grid with an obstacle at `(0, 2)`

**WHEN**
* The command sequence `F` is executed

**THEN**
* The simulator outputs:
  ```
  BLOCKED 0 2 N
  0 1 N
  ```

---

### SCENARIO 4: Commands after a blocked move continue executing

**Scenario ID**: NAV-STORY-002-S4

**GIVEN**
* The rover starts at `(0, 0)` facing `N` on a 10×10 grid with an obstacle at `(0, 1)`

**WHEN**
* The command sequence `FRF` is executed

**THEN**
* The simulator outputs exactly:
  ```
  BLOCKED 0 1 N
  1 0 E
  ```

---

## Infrastructure Sub-Stories

### NAV-INFRA-002.1: Dockerfile continues to build; test suite passes with obstacle tests added
**Parent:** NAV-STORY-002
**Architecture references:** §7.2, §7.4, §7.6, ADR-005, QS-9, QS-11

The `Dockerfile` from NAV-INFRA-001.1 must continue to build without error after obstacle-handling tests are added to `tests/`. The test suite runs via the explicit command `docker run --rm rover pytest tests/` (QS-11); the default `docker run --rm rover` still executes the simulator on the bundled example file (ADR-005).

#### SCENARIO 1: Image builds and pytest passes with obstacle tests present

**Scenario ID**: NAV-INFRA-002.1-S1

**GIVEN**
* The `Dockerfile` based on `python:3.12-slim` exists, `requirements.txt` pins `pytest==9.2.0`, and `tests/` contains both clear-grid and obstacle tests

**WHEN**
* `docker build -t rover .` is executed, then `docker run --rm rover pytest tests/` is executed

**THEN**
* `docker build` exits with code `0`
* `docker run --rm rover pytest tests/` exits with code `0`
* pytest output reports all tests passed

---

### NAV-INFRA-002.2: Obstacle state is held in memory; no disk writes during a run
**Parent:** NAV-STORY-002
**Architecture references:** §5.1, §5.2 Terrain component, TC-4, ADR-001

The obstacle set is stored in the `Grid` instance in memory, constructed once before `rover.execute()` is called and never mutated or persisted during the run (§8.3 Immutability of Terrain).

#### SCENARIO 1: Grid with obstacles constructed and queried without filesystem access

**Scenario ID**: NAV-INFRA-002.2-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(0, 2), (3, 7)})`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("FFF")` is called

**THEN**
* The call returns without touching the filesystem
* The returned blocked-events list contains exactly two entries, each recording target cell `(0, 2)` and direction `"N"`
* The returned final state is `(0, 1, "N")`

---

### NAV-INFRA-002.3: No event handling or message broker
**Parent:** NAV-STORY-002
**Architecture references:** §3.1, §5.1, ADR-001

Not applicable. The architecture defines a single-process CLI application with no network interfaces, no message brokers, and no event bus (§3.1, §5.1, ADR-001). Blocked moves are recorded as entries in a plain Python list returned by `rover.execute()`; no publish/subscribe mechanism exists.

---

### NAV-INFRA-002.4: navigation.py and terrain.py contain no I/O calls
**Parent:** NAV-STORY-002
**Architecture references:** §5.2, §8.2, §8.5, QS-7, ADR-004

`navigation.py` and `terrain.py` must contain no `print()`, `open()`, or `sys.exit()` calls. The `BLOCKED` lines visible in the simulator's output are formatted and printed exclusively by Mission Control (§5.2, §8.2). This is verifiable by static inspection (QS-7).

#### SCENARIO 1: Neither navigation.py nor terrain.py contain I/O calls

**Scenario ID**: NAV-INFRA-002.4-S1

**GIVEN**
* The files `src/navigation.py` and `src/terrain.py` exist

**WHEN**
* Both files are inspected for the strings `print(`, `open(`, and `sys.exit(`

**THEN**
* None of those strings appear in either file

---

## Backend Sub-Stories

### NAV-BE-002.1: Grid.is_free returns False for obstacle cells
**Parent:** NAV-STORY-002
**Architecture references:** §5.2 Terrain component, §5.4 Interface Summary, ADR-004, R-2, QS-6

`Grid.is_free(x, y)` must return `False` when `(x, y)` is in the obstacle set passed to the constructor. This extends NAV-BE-001.2, which only tested the obstacle-free case.

#### SCENARIO 1: is_free returns False for a cell in the obstacle set

**Scenario ID**: NAV-BE-002.1-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(2, 4), (3, 7)})`

**WHEN**
* `grid.is_free(2, 4)` is called

**THEN**
* The return value is `False`

---

#### SCENARIO 2: is_free returns True for a cell adjacent to an obstacle

**Scenario ID**: NAV-BE-002.1-S2

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(2, 4)})`

**WHEN**
* `grid.is_free(2, 5)` is called

**THEN**
* The return value is `True`

---

### NAV-BE-002.2: Rover.execute() records a BLOCKED event and skips a blocked forward move
**Parent:** NAV-STORY-002
**Architecture references:** §5.2 Navigation component, §5.4 Interface Summary, §6.2 Runtime Scenario, §8.3 Domain Model Conventions, ADR-003, ADR-004, DC-3, R-4, A-3, QS-2

Extend `Rover.execute()` so that when `grid.is_free(target_x, target_y)` returns `False` for a forward command, the rover's position is left unchanged and one blocked event — recording the target cell and the current heading at the time of the block — is appended to the blocked-events list. Execution continues with the next command. The final return value is `((final_x, final_y, final_direction), blocked_events)` where `blocked_events` is a list of `(blocked_x, blocked_y, direction)` tuples, one per blocked command.

#### SCENARIO 1: Single blocked F appends one event and position is unchanged

**Scenario ID**: NAV-BE-002.2-S1

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(0, 2)})`
* `rover = Rover(x=0, y=1, direction="N", grid=grid)`

**WHEN**
* `rover.execute("F")` is called

**THEN**
* The returned blocked-events list is `[(0, 2, "N")]`
* The returned final state is `(0, 1, "N")`

---

#### SCENARIO 2: Two blocked F commands on the same cell produce two events

**Scenario ID**: NAV-BE-002.2-S2

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(0, 2)})`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("FFF")` is called

**THEN**
* The returned blocked-events list is `[(0, 2, "N"), (0, 2, "N")]`
* The returned final state is `(0, 1, "N")`

---

#### SCENARIO 3: Execution continues after a blocked move

**Scenario ID**: NAV-BE-002.2-S3

**GIVEN**
* `grid = Grid(width=10, height=10, obstacles={(0, 1)})`
* `rover = Rover(x=0, y=0, direction="N", grid=grid)`

**WHEN**
* `rover.execute("FRF")` is called

**THEN**
* The returned blocked-events list is `[(0, 1, "N")]`
* The returned final state is `(1, 0, "E")`

---

## Frontend Sub-Stories

Not applicable. The Mars Rover Simulator is a command-line application with no web, GUI, or browser interface (§3.1, TC-3, ADR-001). `BLOCKED` lines are formatted and written to stdout by Mission Control only.
