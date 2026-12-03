# Mission Control — Story Bundles

# MC-STORY-001: Submit a mission via an input file and read the result on stdout

**Priority:** CORE
**Architecture references:** §1.2 R-6, A-4, A-5; §3.4 Inputs and Outputs; §4.4 Input File Format; §4.5 Output Format; §5.2 Mission Control component; §5.3 Module Structure; §6.1 Runtime Scenario; §8.1 Input Validation; §8.2 Error Handling and Exit Codes; ADR-003; TC-6; CV-1

**AS A** Mission Operator
**I WANT** to describe a mission in a plain-text file and pass it to the simulator as a command-line argument
**SO THAT** I receive the rover's final position and any blocked moves printed to stdout without writing any code

---

### SCENARIO 1: Valid four-group file (with obstacles) produces correct output

**Scenario ID**: MC-STORY-001-S1

**GIVEN**
* An input file containing:
  ```
  10 10

  2 4
  3 7

  0 0 N

  FFRFF
  ```
* The file path is passed as the sole CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stdout contains exactly `2 2 E` on a single line
* The process exits with code `0`

---

### SCENARIO 2: Valid three-group file (no obstacles) produces correct output

**Scenario ID**: MC-STORY-001-S2

**GIVEN**
* An input file containing:
  ```
  10 10

  0 0 N

  FFRFF
  ```
* The file path is passed as the sole CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stdout contains exactly `2 2 E` on a single line
* The process exits with code `0`

---

### SCENARIO 3: Comment lines in the input file are ignored

**Scenario ID**: MC-STORY-001-S3

**GIVEN**
* An input file containing:
  ```
  # grid size
  10 10

  # rover start
  0 0 N

  # commands
  RRR
  ```
* The file path is passed as the sole CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stdout contains exactly `0 0 W` on a single line
* The process exits with code `0`

---

### SCENARIO 4: Mission with blocked moves produces BLOCKED lines before the final position

**Scenario ID**: MC-STORY-001-S4

**GIVEN**
* An input file containing:
  ```
  10 10

  0 2

  0 0 N

  FFF
  ```
* The file path is passed as the sole CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stdout contains exactly:
  ```
  BLOCKED 0 2 N
  BLOCKED 0 2 N
  0 1 N
  ```
* The process exits with code `0`

---

## Infrastructure Sub-Stories

### MC-INFRA-001.1: Dockerfile builds; default CMD runs the simulator on the bundled example; test suite runs explicitly
**Parent:** MC-STORY-001
**Architecture references:** §7.2, §7.3, §7.4, §7.6, ADR-005, QS-9, QS-10, QS-11

Mission Control owns the entry point. The `Dockerfile` based on `python:3.12-slim` sets `WORKDIR /app`, `ENV PYTHONPATH=/app/src`, copies `requirements.txt` (pinning `pytest==9.2.0`), installs it, then copies `src/`, `tests/`, and `examples/`. The default `CMD` is `["python", "src/mission_control.py", "examples/mission.txt"]` (ADR-005). Running `docker run --rm rover` with no arguments executes the simulator on the bundled `examples/mission.txt` and prints the result to stdout; no host files are needed. The test suite runs only via the explicit override `docker run --rm rover pytest tests/` (QS-11).

#### SCENARIO 1: Default run prints correct output for the bundled example and exits with code 0

**Scenario ID**: MC-INFRA-001.1-S1

**GIVEN**
* The `rover` image has been built from a clean clone using `docker build -t rover .`
* `examples/mission.txt` describes a 5×5 grid, obstacle at `2 2`, rover at `0 0 N`, commands `FFRFF` (§7.6)

**WHEN**
* `docker run --rm rover` is executed with no additional arguments

**THEN**
* stdout contains exactly two lines:
  ```
  BLOCKED 2 2 E
  1 2 E
  ```
* The process exits with code `0`

---

#### SCENARIO 2: Explicit test command runs all tests and exits with code 0

**Scenario ID**: MC-INFRA-001.1-S2

**GIVEN**
* The `rover` image has been built successfully
* `tests/` contains integration tests for Mission Control including tests that call `main()` and capture stdout/stderr

**WHEN**
* `docker run --rm rover pytest tests/` is executed

**THEN**
* The command exits with code `0`
* pytest output reports all tests passed

---

#### SCENARIO 3: Operator-supplied mission file is run via a bind mount at /data/mission.txt

**Scenario ID**: MC-INFRA-001.1-S3

**GIVEN**
* The `rover` image has been built
* A valid input file `mission.txt` exists in the current directory containing a 10×10 grid, no obstacles, rover at `(0, 0, N)`, and commands `FFRFF`

**WHEN**
* `docker run --rm -v "$(pwd)/mission.txt:/data/mission.txt:ro" rover python src/mission_control.py /data/mission.txt` is executed (§7.3)

**THEN**
* The command exits with code `0`
* stdout contains exactly `2 2 E`

---

### MC-INFRA-001.2: Input file is the only data source; all state is held in memory for one run
**Parent:** MC-STORY-001
**Architecture references:** §3.1, §5.1, §5.2 Mission Control component, TC-4, ADR-001, ADR-003

The input file is read once at startup by Mission Control. All parsed data (`Grid`, `Rover`) is held in memory for the duration of the run. Nothing is written to disk or any external store during or after the simulation (TC-4).

#### SCENARIO 1: Simulator reads the input file once and holds all state in memory

**Scenario ID**: MC-INFRA-001.2-S1

**GIVEN**
* A valid three-group input file exists at a known path
* The simulator process is started with that path as the CLI argument

**WHEN**
* The simulation completes and the process exits

**THEN**
* No files other than the input file were opened during the run
* No new files exist in the working directory after the run
* The process exits with code `0`

---

### MC-INFRA-001.3: No event handling or message broker
**Parent:** MC-STORY-001
**Architecture references:** §3.1, §5.1, ADR-001

Not applicable. The architecture defines a single-process CLI application with no network interfaces, no message brokers, and no event bus (§3.1, §5.1, ADR-001). Mission Control calls `rover.execute()` synchronously and formats the returned data directly; there is no publish/subscribe mechanism.

---

### MC-INFRA-001.4: Exit codes and stdio contracts
**Parent:** MC-STORY-001
**Architecture references:** §8.2, §8.5, TC-6, ADR-003

On success the simulator exits with code `0` and all output goes to stdout. Mission Control is the only component that calls `print()` or `sys.exit()`; `terrain.py` and `navigation.py` contain neither (QS-7, §8.5).

#### SCENARIO 1: Successful run exits with code 0 and writes only to stdout

**Scenario ID**: MC-INFRA-001.4-S1

**GIVEN**
* A valid input file producing a simulation with no blocked moves

**WHEN**
* The simulator is run with that file

**THEN**
* The process exits with code `0`
* stderr is empty
* stdout contains exactly one line in the format `x y direction`

---

#### SCENARIO 2: Only mission_control.py contains print and sys.exit calls

**Scenario ID**: MC-INFRA-001.4-S2

**GIVEN**
* The files `src/terrain.py` and `src/navigation.py` exist

**WHEN**
* Both files are inspected for the strings `print(`, `open(`, and `sys.exit(`

**THEN**
* None of those strings appear in either file

---

## Backend Sub-Stories

### MC-BE-001.1: Parse a valid four-group input file into domain objects
**Parent:** MC-STORY-001
**Architecture references:** §4.4 Input File Format, §5.2 Mission Control component, §8.1 Input Validation, ADR-003, TC-6

Implement the parser in `src/mission_control.py`. It reads a UTF-8 plain-text file, strips comment lines (starting with `#`) and blank lines to form groups, then constructs and returns a `Grid` and the rover's starting state `(x, y, direction, commands)`. With four groups: group 1 is grid dimensions, group 2 is obstacle coordinates (one `x y` pair per line), group 3 is rover starting state (`x y direction`), group 4 is the command string.

#### SCENARIO 1: Four-group file with obstacles parses to correct Grid and rover state

**Scenario ID**: MC-BE-001.1-S1

**GIVEN**
* A file with groups: `10 10` / `2 4\n3 7` / `0 0 N` / `FFRFF`

**WHEN**
* The parser processes the file

**THEN**
* The returned `Grid` has `width=10`, `height=10`, and `obstacles={(2, 4), (3, 7)}`
* The returned rover starting state is `x=0`, `y=0`, `direction="N"`
* The returned command string is `"FFRFF"`

---

#### SCENARIO 2: Three-group file without obstacles parses to a Grid with an empty obstacle set

**Scenario ID**: MC-BE-001.1-S2

**GIVEN**
* A file with groups: `10 10` / `0 0 N` / `FFRFF`

**WHEN**
* The parser processes the file

**THEN**
* The returned `Grid` has `width=10`, `height=10`, and `obstacles=set()`
* The returned rover starting state is `x=0`, `y=0`, `direction="N"`
* The returned command string is `"FFRFF"`

---

#### SCENARIO 3: Comment lines and blank lines are stripped before grouping

**Scenario ID**: MC-BE-001.1-S3

**GIVEN**
* A file containing comment lines starting with `#` interspersed among the data lines

**WHEN**
* The parser processes the file

**THEN**
* The same `Grid`, rover state, and command string are produced as if the comment lines were absent

---

#### SCENARIO 4: Separator lines containing only spaces or tabs count as blank lines

**Scenario ID**: MC-BE-001.1-S4

**GIVEN**
* A file identical to the three-group file in S2 except that one or more group-separator lines contain only spaces or tab characters instead of being completely empty (§4.4 Input File Format, §7.6 Portability)

**WHEN**
* The parser processes the file

**THEN**
* The returned `Grid` has `width=10`, `height=10`, and `obstacles=set()`
* The returned rover starting state is `x=0`, `y=0`, `direction="N"`
* The returned command string is `"FFRFF"`

---

#### SCENARIO 5: A file that starts with a UTF-8 byte order mark parses identically to one without it

**Scenario ID**: MC-BE-001.1-S5

**GIVEN**
* A file byte-for-byte identical to the three-group file in S2 except that it begins with the UTF-8 BOM sequence `\xef\xbb\xbf` (as written by Windows Notepad) (§4.4 Input File Format, §7.6 Portability)

**WHEN**
* The parser processes the file

**THEN**
* The returned `Grid` has `width=10`, `height=10`, and `obstacles=set()`
* The returned rover starting state is `x=0`, `y=0`, `direction="N"`
* The returned command string is `"FFRFF"`

---

#### SCENARIO 6: A comment line indented with leading spaces is ignored like any other comment

**Scenario ID**: MC-BE-001.1-S6

**GIVEN**
* A three-group file identical to S2 (`10 10` / `0 0 N` / `FFRFF`) except that one line reads `  # note` (two leading spaces before the `#`)

**WHEN**
* The parser processes the file

**THEN**
* The returned `Grid` has `width=10`, `height=10`, and `obstacles=set()`
* The returned rover starting state is `x=0`, `y=0`, `direction="N"`
* The returned command string is `"FFRFF"`

---

### MC-BE-001.2: Invoke the simulation and format the result for stdout
**Parent:** MC-STORY-001
**Architecture references:** §4.5 Output Format, §5.2 Mission Control component, §5.4 Interface Summary, §6.1 Runtime Scenario, ADR-003, R-5, A-3

After parsing, Mission Control constructs a `Rover`, calls `rover.execute(commands)`, and formats the result. Each entry in the returned blocked-events list is printed as `BLOCKED bx by direction`. The final state is printed as `fx fy direction`. All output goes to stdout.

#### SCENARIO 1: No blocked moves produces a single output line

**Scenario ID**: MC-BE-001.2-S1

**GIVEN**
* Parsed input: `Grid(10, 10, set())`, rover start `(0, 0, "N")`, commands `"FFRFF"`

**WHEN**
* `main()` runs the simulation and formats the output

**THEN**
* stdout contains exactly one line: `2 2 E`

---

#### SCENARIO 2: Blocked moves are printed before the final position line

**Scenario ID**: MC-BE-001.2-S2

**GIVEN**
* Parsed input: `Grid(10, 10, {(0, 2)})`, rover start `(0, 0, "N")`, commands `"FFF"`

**WHEN**
* `main()` runs the simulation and formats the output

**THEN**
* stdout contains exactly three lines in order:
  ```
  BLOCKED 0 2 N
  BLOCKED 0 2 N
  0 1 N
  ```

---

## Frontend Sub-Stories

Not applicable. The Mars Rover Simulator is a command-line application with no web, GUI, or browser interface (§3.1, TC-3, ADR-001). The operator interacts with the simulator through the shell only.

---

# MC-STORY-002: Receive a clear error when the input file is invalid

**Priority:** SUPPORTING
**Architecture references:** §1.2 A-5; §3.4 Inputs and Outputs; §4.4 Input File Format; §5.2 Mission Control component; §6.3 Runtime Scenario; §8.1 Input Validation; §8.2 Error Handling and Exit Codes; ADR-003; TC-6

**AS A** Mission Operator
**I WANT** the simulator to print a descriptive error message to stderr and exit with code 1 when my input file is malformed
**SO THAT** I know exactly what is wrong with the file and can correct it without guessing

---

### SCENARIO 1: Missing input file argument prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S1

**GIVEN**
* The simulator is invoked with no CLI arguments

**WHEN**
* The process starts

**THEN**
* stderr contains exactly one line matching `Error: <description>`
* stdout is empty
* The process exits with code `1`

---

### SCENARIO 2: Input file with wrong group count prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S2

**GIVEN**
* An input file that contains only two non-comment, non-blank groups (fewer than the required 3)
* The file path is passed as the CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stderr contains exactly one line matching `Error: <description>`
* stdout is empty
* The process exits with code `1`

---

### SCENARIO 3: Obstacle coordinate outside the grid prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S3

**GIVEN**
* An input file with a 10×10 grid and an obstacle coordinate of `(12, 4)` which is outside `[0, 10)` × `[0, 10)`
* The file path is passed as the CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stderr contains exactly one line: `Error: obstacle coordinate (12, 4) is outside the grid (10x10)`
* stdout is empty
* The process exits with code `1`

---

### SCENARIO 4: Unknown character in the command string prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S4

**GIVEN**
* An input file with a valid grid, rover start, and a command string containing the character `X`
* The file path is passed as the CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stderr contains exactly one line: `Error: unknown command character 'X' in command string`
* stdout is empty
* The process exits with code `1`

---

### SCENARIO 5: Rover starting position on an obstacle cell prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S5

**GIVEN**
* An input file with a 10×10 grid, an obstacle at `(0, 0)`, and rover starting position `(0, 0, N)`
* The file path is passed as the CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stderr contains exactly one line: `Error: rover starting position (0, 0) is an obstacle cell`
* stdout is empty
* The process exits with code `1`

---

### SCENARIO 6: A path argument that points to a non-existent file prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S6

**GIVEN**
* The simulator is invoked with a CLI argument `missions/nonexistent.txt` that does not exist on the filesystem

**WHEN**
* The process starts and `main()` attempts to open the file

**THEN**
* stderr contains exactly one line: `Error: input file not found: 'missions/nonexistent.txt'`
* stdout is empty
* The process exits with code `1`

---

### SCENARIO 7: Rover direction 'X' in the input file prints an error and exits with code 1

**Scenario ID**: MC-STORY-002-S7

**GIVEN**
* An input file with a valid 10×10 grid, no obstacles, and rover section line `0 0 X`
* The file path is passed as the CLI argument

**WHEN**
* The simulator is run with that file

**THEN**
* stderr contains exactly one line: `Error: rover direction must be one of N, S, E, W, got 'X'`
* stdout is empty
* The process exits with code `1`

---

## Infrastructure Sub-Stories

### MC-INFRA-002.1: Dockerfile continues to build; test suite passes with invalid-input tests added
**Parent:** MC-STORY-002
**Architecture references:** §7.2, §7.4, §7.6, ADR-005, QS-9, QS-11

The existing `Dockerfile` based on `python:3.12-slim` must continue to build without error after invalid-input tests are added to `tests/`. The test suite runs via the explicit command `docker run --rm rover pytest tests/` (QS-11); the default `docker run --rm rover` still runs the simulator on the bundled example file and is not the test command (ADR-005).

#### SCENARIO 1: Image builds and pytest passes with invalid-input tests present

**Scenario ID**: MC-INFRA-002.1-S1

**GIVEN**
* The `Dockerfile` based on `python:3.12-slim` exists, `requirements.txt` pins `pytest==9.2.0`, `src/` contains all three modules, `examples/mission.txt` is present, and `tests/` includes tests for all validation error paths

**WHEN**
* `docker build -t rover .` is executed, then `docker run --rm rover pytest tests/` is executed

**THEN**
* `docker build` exits with code `0`
* `docker run --rm rover pytest tests/` exits with code `0`
* pytest output reports all tests passed

---

### MC-INFRA-002.2: No domain objects are constructed when input is invalid
**Parent:** MC-STORY-002
**Architecture references:** §5.1, §5.2 Mission Control component, §6.3 Runtime Scenario, TC-4, ADR-001

Validation happens entirely inside Mission Control before any `Grid` or `Rover` is constructed (§6.3, §8.1). On a validation failure no partial state is created in memory and no output is written to stdout.

#### SCENARIO 1: Validation failure leaves no domain objects constructed

**Scenario ID**: MC-INFRA-002.2-S1

**GIVEN**
* An input file whose obstacle section contains a coordinate outside the grid

**WHEN**
* The simulator is run with that file

**THEN**
* No `Grid` or `Rover` instance is constructed during the run
* stdout is empty
* stderr contains one `Error:` line
* The process exits with code `1`

---

### MC-INFRA-002.3: No event handling or message broker
**Parent:** MC-STORY-002
**Architecture references:** §3.1, §5.1, ADR-001

Not applicable. The architecture defines a single-process CLI application with no network interfaces, no message brokers, and no event bus (§3.1, §5.1, ADR-001). Validation errors are raised as Python exceptions caught by Mission Control, which prints the message and exits; no publish/subscribe mechanism exists.

---

### MC-INFRA-002.4: Error output goes to stderr; exit code is 1; stdout is empty
**Parent:** MC-STORY-002
**Architecture references:** §8.2, §8.5, TC-6, ADR-003

On any validation failure Mission Control prints exactly one `Error: <description>` line to stderr, writes nothing to stdout, and exits with code `1` (§8.2). No logging framework is used (§8.5).

#### SCENARIO 1: Invalid input produces output only on stderr with exit code 1

**Scenario ID**: MC-INFRA-002.4-S1

**GIVEN**
* An input file with a command string containing an unknown character `X`

**WHEN**
* The simulator is run with that file

**THEN**
* The process exits with code `1`
* stderr contains exactly one line starting with `Error:`
* stdout is empty

---

## Backend Sub-Stories

### MC-BE-002.1: Validate grid dimensions, obstacle coordinates, rover starting state, and command string
**Parent:** MC-STORY-002
**Architecture references:** §4.4 Input File Format, §5.2 Mission Control component, §6.3 Runtime Scenario, §8.1 Input Validation, §8.2 Error Handling and Exit Codes, ADR-003, A-5, TC-6

Implement all structural validation checks inside the parser in `src/mission_control.py` before any domain object is constructed (§8.1). Each check that fails must raise an exception carrying the exact error message shown in §8.2. The checks are:

- Group count is 3 or 4; otherwise error.
- Grid section contains exactly two positive integers; otherwise error.
- Obstacle section (4-group form): every line is exactly two integers and every coordinate is within `[0, width)` × `[0, height)`; otherwise error naming the offending coordinate and grid size.
- Rover starting state: exactly two integers and one direction from `{N, S, E, W}`, position within the grid, position not on an obstacle cell; otherwise error naming the violation.
- Command string: contains only characters from `{F, R, L}`; otherwise error naming the offending character.

#### SCENARIO 1: Group count of 2 raises a validation error

**Scenario ID**: MC-BE-002.1-S1

**GIVEN**
* A file producing only 2 non-comment, non-blank groups after stripping

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with a message describing the wrong group count
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 2: Obstacle coordinate outside the grid raises an error naming the coordinate and grid size

**Scenario ID**: MC-BE-002.1-S2

**GIVEN**
* A four-group file with a 10×10 grid and obstacle coordinate `(12, 4)`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `obstacle coordinate (12, 4) is outside the grid (10x10)`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 3: Unknown command character raises an error naming the character

**Scenario ID**: MC-BE-002.1-S3

**GIVEN**
* A file with a valid grid, valid rover start, and command string `"FXL"`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `unknown command character 'X' in command string`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 4: Rover starting position on an obstacle cell raises an error

**Scenario ID**: MC-BE-002.1-S4

**GIVEN**
* A four-group file with a 10×10 grid, obstacle at `(0, 0)`, and rover starting position `(0, 0, N)`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `rover starting position (0, 0) is an obstacle cell`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 5: Input file does not exist raises an error naming the path

**Scenario ID**: MC-BE-002.1-S5

**GIVEN**
* `main()` is called with a path argument `'missions/nonexistent.txt'` that does not exist on the filesystem

**WHEN**
* `main()` attempts to open the file

**THEN**
* A validation error is raised and caught by `main()`, which prints exactly `Error: input file not found: 'missions/nonexistent.txt'` to stderr
* stdout is empty
* The process exits with code `1`

---

#### SCENARIO 6: File with no data lines (empty or only comments) raises a group-count error

**Scenario ID**: MC-BE-002.1-S6

**GIVEN**
* A file whose every line is either blank or starts with `#`, so stripping comments and blank lines produces zero groups

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `expected 3 or 4 groups, got 0`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 7: Grid line that is not two integers raises an error naming the offending value

**Scenario ID**: MC-BE-002.1-S7

**GIVEN**
* A file whose first data group is the single line `a b`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `grid line must be two positive integers, got 'a b'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 8: Grid line with three numbers raises an error naming the offending value

**Scenario ID**: MC-BE-002.1-S8

**GIVEN**
* A file whose first data group is the single line `5 5 5`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `grid line must be two positive integers, got '5 5 5'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 9: Grid width or height of zero or negative raises an error naming the offending values

**Scenario ID**: MC-BE-002.1-S9

**GIVEN**
* A file whose first data group is the single line `0 0`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `grid width and height must be positive integers, got (0, 0)`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 10: Obstacle line that is not exactly two integers raises an error naming the offending value

**Scenario ID**: MC-BE-002.1-S10

**GIVEN**
* A four-group file with a valid 10×10 grid and an obstacle section whose first line is `2` (a single integer, not a coordinate pair)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `obstacle line must be two integers, got '2'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 11: Rover line that does not have exactly two integers and a direction raises an error

**Scenario ID**: MC-BE-002.1-S11

**GIVEN**
* A three-group file with a valid 10×10 grid and a rover section whose line is `0 0` (missing the direction character)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `rover line must be two integers and a direction, got '0 0'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 12: Rover direction not in {N, S, E, W} raises an error naming the offending character

**Scenario ID**: MC-BE-002.1-S12

**GIVEN**
* A three-group file with a valid 10×10 grid and a rover section whose line is `0 0 X`

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `rover direction must be one of N, S, E, W, got 'X'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 13: Rover starting position outside the grid raises an error naming the position and grid size

**Scenario ID**: MC-BE-002.1-S13

**GIVEN**
* A three-group file with a 5×5 grid and a rover section whose line is `7 7 N` (position `(7, 7)` is outside `[0, 5)` × `[0, 5)`)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `rover starting position (7, 7) is outside the grid (5x5)`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 14: Obstacle line with two non-integer tokens raises an error naming the offending value

**Scenario ID**: MC-BE-002.1-S14

**GIVEN**
* A four-group file with a valid 10×10 grid and an obstacle section whose first line is `x y` (two tokens that are not integers)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `obstacle line must be two integers, got 'x y'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 15: Rover line with non-integer coordinate tokens raises an error naming the offending value

**Scenario ID**: MC-BE-002.1-S15

**GIVEN**
* A three-group file with a valid 10×10 grid and a rover section whose line is `a b N` (coordinate tokens that are not integers)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `rover line must be two integers and a direction, got 'a b N'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 16: `open` raises PermissionError — handled in `main()` as one stderr line, empty stdout, exit 1

**Scenario ID**: MC-BE-002.1-S16

**GIVEN**
* `main()` is called with a path `'restricted/mission.txt'`
* `open('restricted/mission.txt')` raises `PermissionError` with `strerror` `'Permission denied'` (§8.1, §8.2)

**WHEN**
* `main()` attempts to open the file

**THEN**
* stderr contains exactly one line: `Error: cannot read input file 'restricted/mission.txt': Permission denied`
* stdout is empty
* The process exits with code `1`

---

#### SCENARIO 17: Path is a directory — handled in `main()` as one stderr line, empty stdout, exit 1

**Scenario ID**: MC-BE-002.1-S17

**GIVEN**
* `main()` is called with a path `'some/directory'` that exists on the filesystem as a directory
* `open('some/directory')` raises `IsADirectoryError` with `strerror` `'Is a directory'` (§8.1, §8.2)

**WHEN**
* `main()` attempts to open the file

**THEN**
* stderr contains exactly one line: `Error: cannot read input file 'some/directory': Is a directory`
* stdout is empty
* The process exits with code `1`

---

#### SCENARIO 18: File starts with bytes FF FE FF and is not valid UTF-8 — handled in `main()` as one stderr line, empty stdout, exit 1

**Scenario ID**: MC-BE-002.1-S18

**GIVEN**
* `main()` is called with a path `'binary.txt'`
* The file begins with bytes `\xff\xfe\xff` and cannot be decoded as UTF-8 (§4.4 Input File Format, §8.1, §8.2)

**WHEN**
* `main()` reads the file

**THEN**
* stderr contains exactly one line: `Error: input file is not valid UTF-8: 'binary.txt'`
* stdout is empty
* The process exits with code `1`

---

#### SCENARIO 19: First group spans two lines (missing separator) — grid line tokens joined into one error message

**Scenario ID**: MC-BE-002.1-S19

**GIVEN**
* A file whose first group contains the two lines `5 5` and `2 2` with no blank-line separator between them, followed by a valid rover group and commands group (§4.4 Input File Format, §8.1)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `grid line must be two positive integers, got '5 5 2 2'`
* No `Grid` or `Rover` is constructed

---

#### SCENARIO 20: Command group split over two lines — handled as one stderr line, empty stdout, exit 1

**Scenario ID**: MC-BE-002.1-S20

**GIVEN**
* A file with valid grid and rover groups and a command group that contains two lines `FF` and `RF` with no blank-line separator between them (§4.4 Input File Format, §8.1, §8.2)

**WHEN**
* The parser processes the file

**THEN**
* A validation error is raised with message `command string must be a single line`
* No `Grid` or `Rover` is constructed

---

### MC-BE-002.2: Catch validation errors in main() and write to stderr with exit code 1
**Parent:** MC-STORY-002
**Architecture references:** §5.2 Mission Control component, §6.3 Runtime Scenario, §8.1 Input Validation, §8.2 Error Handling and Exit Codes, ADR-003

`main()` in `src/mission_control.py` wraps the parse-and-run sequence in a handler that catches validation errors, prints `Error: <message>` to stderr, and exits with code `1`. On success it exits with code `0`. No output is written to stdout on error.

#### SCENARIO 1: Validation error in main() writes to stderr and exits with code 1

**Scenario ID**: MC-BE-002.2-S1

**GIVEN**
* `main()` is called with a path to a file whose command string contains `'X'`

**WHEN**
* `main()` runs

**THEN**
* stderr receives exactly the line `Error: unknown command character 'X' in command string`
* stdout receives nothing
* The process exits with code `1`

---

#### SCENARIO 2: Valid input in main() writes to stdout and exits with code 0

**Scenario ID**: MC-BE-002.2-S2

**GIVEN**
* `main()` is called with a path to a valid three-group file: 10×10 grid, rover at `(0, 0, N)`, commands `"RRR"`

**WHEN**
* `main()` runs

**THEN**
* stdout receives exactly the line `0 0 W`
* stderr receives nothing
* The process exits with code `0`

---

## Frontend Sub-Stories

Not applicable. The Mars Rover Simulator is a command-line application with no web, GUI, or browser interface (§3.1, TC-3, ADR-001). Error messages are written to stderr by Mission Control; there is no UI layer to display them.
