# Mars Rover Simulator

A command-line program that simulates a rover navigating a grid on Mars. You
give it a starting position, a map of obstacles, and a sequence of movement
commands; it reports where the rover ends up — including every move that was
blocked by an obstacle.

Built as the capstone kata for the course
[Agentic SDLC: Building a Software Factory](https://github.com/LabSoft-AI/Agentic-SDLC-Software-Factory-2026-11-16).

## What it solves

The [Mars Rover kata](https://codingdojo.org/kata/mars-rover/) asks you to
implement a rover that accepts cardinal-direction commands on a bounded grid
and handles obstacles. This simulator covers all seven requirements from the
architecture (R-1 through R-7):

- Accept a starting position `(x, y)` and facing direction `N / S / E / W`
  (R-1).
- Accept a map of obstacle coordinates on a grid of configurable size (R-2).
- Accept a command string of `F` (forward), `R` (turn right 90°), `L` (turn
  left 90°) characters (R-3).
- When a forward move would land the rover on an obstacle, skip that command
  and continue — do not stop the run (R-4).
- Report the final position and direction after all commands execute (R-5).
- Run as a CLI application: input from a plain-text file, output to stdout (R-6).
- Build and run inside Docker with no other tooling required (R-7).

Grid edges wrap toroidally (assumption A-1 from §1.2 of the
[architecture](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/01-introduction-and-goals.md)): a rover
moving off one edge reappears on the opposite side, recorded in
[ADR-002](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/09-architecture-decisions.md#adr-002-toroidal-edge-wrapping).

## Tech stack and architecture

| Concern | Choice |
|---------|--------|
| Language | Python 3.12 standard library |
| Testing | pytest 9.2.0 |
| Runtime | Docker (`python:3.12-slim`) |

The simulator is organised as three bounded contexts, each a Python module
([ADR-004](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/09-architecture-decisions.md#adr-004-three-bounded-contexts-as-python-modules-with-an-explicit-dependency-rule)):

| Module | Context | Responsibility |
|--------|---------|----------------|
| `terrain.py` | Terrain | Grid dimensions, obstacle positions, edge wrapping, cell availability |
| `navigation.py` | Navigation | Rover position, heading, command execution |
| `mission_control.py` | Mission Control | Input parsing, output formatting, CLI entry point |

Dependency rule: `mission_control` → `navigation` → `terrain`. `terrain`
depends on nothing and can be tested entirely in isolation.

Full architecture documentation follows the arc42 template:

- [Chapter 1 — Introduction and Goals](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/01-introduction-and-goals.md)
- [Chapter 2 — Constraints](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/02-constraints.md)
- [Chapter 3 — Context and Scope](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/03-context-and-scope.md)
- [Chapter 4 — Solution Strategy](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/04-solution-strategy.md)
- [Chapter 5 — Building Block View](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/05-building-block-view.md)
- [Chapter 6 — Runtime View](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/06-runtime-view.md)
- [Chapter 7 — Deployment View](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/07-deployment-view.md)
- [Chapter 8 — Cross-cutting Concepts](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/08-cross-cutting-concepts.md)
- [Chapter 9 — Architecture Decisions (ADR-001–ADR-005)](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/09-architecture-decisions.md)
- [Chapter 10 — Quality Requirements](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/10-quality-requirements.md)
- [Chapter 11 — Risks and Technical Debts](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/11-risks-and-technical-debts.md)
- [Chapter 12 — Glossary](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/12-glossary.md)

## Input format

The input file is plain-text UTF-8 with blank-line-separated sections
([§4.4](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/04-solution-strategy.md#44-input-file-format)).
Four sections include obstacles; three sections omit them.

```
# grid dimensions (width height)
5 5

# obstacles (one "x y" per line)
2 2

# rover starting state (x y direction)
0 0 N

# commands (F = forward, R = turn right, L = turn left)
FFRFF
```

`examples/mission.txt`, bundled in the image, contains the same mission without the comment lines (comments are optional, §4.4).

## Output format

On success, one line of `x y direction`; each blocked move adds a preceding
`BLOCKED x y direction` line
([§4.5](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/docs/architecture/04-solution-strategy.md#45-output-format)):

```
BLOCKED 2 2 E
1 2 E
```

On invalid input, the program exits with code 1 and prints one line to stderr;
stdout is empty:

```
Error: unknown command character 'X' in command string
```

## Build and run

The only requirement on the host is Docker.

```bash
docker build -t rover .
```

**Default run** — executes the simulator on the bundled `examples/mission.txt`
(5×5 grid, obstacle at `2 2`, rover starts at `0 0 N`, commands `FFRFF`):

```bash
docker run --rm rover
```

Expected output:

```
BLOCKED 2 2 E
1 2 E
```

The rover moves forward twice (reaching `0 1`, then `0 2`), turns right (now facing E),
moves forward to `1 2`, then tries to move forward to `2 2` — blocked by the obstacle —
so that move is skipped. The rover ends at `1 2 E`.

**Own mission file — Linux / macOS:**

```bash
docker run --rm \
  -v "$(pwd)/mission.txt:/data/mission.txt:ro" \
  rover \
  python src/mission_control.py /data/mission.txt
```

**Own mission file — PowerShell:**

```powershell
docker run --rm -v "${PWD}/mission.txt:/data/mission.txt:ro" rover python src/mission_control.py /data/mission.txt
```

The file is bind-mounted read-only at `/data/mission.txt`; the result prints
to stdout.

## Tests

```bash
docker run --rm rover pytest tests/
```

The suite collects 90 tests across five modules (`test_terrain.py`,
`test_navigation.py`, `test_mission_control.py`, `test_infra.py`,
`test_smoke.py`). Every test name carries a Story/Scenario ID (e.g.
`NAV-BE-001.1-S1`, `MC-STORY-002-S3`) and a GIVEN-WHEN-THEN comment block.

## Documentation site

The full Sphinx site — arc42 architecture chapters, ADRs, and user stories —
is published at:

**<https://antonic00.github.io/agentic-sdlc-aleksandar-antonic/>**

User stories are in
[`docs/user-stories/`](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/tree/main/docs/user-stories), organised by domain
(Navigation, Terrain, Mission Control).

## How it was built

This project was developed using the **agentic software factory** from the
course *Agentic SDLC: Building a Software Factory*. Six specialised Kiro
agents collaborated, each owning one SDLC phase:

| Agent | Role |
|-------|------|
| `git-agent` | Branch strategy, commit conventions, PR workflow |
| `architecture-agent` | arc42 documentation, C4 diagrams, ADRs |
| `requirements-agent` | User story derivation and acceptance criteria |
| `cicd-agent` | GitHub Actions CI pipeline and docs deployment |
| `tdd-bdd-agent` | Strict TDD — one GREEN commit per scenario |
| `sphinx-agent` | Sphinx documentation site |

The agents are defined in [`.kiro/agents/`](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/tree/main/.kiro/agents).

CI runs on pushes to `main`, `feature/**`, and `fix/**`, and on pull requests to
`main`, when code, tests, the Dockerfile, `requirements.txt`, `examples/**`, `.dockerignore`, `.gitattributes`, or the
workflow file change
([`.github/workflows/ci.yml`](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/.github/workflows/ci.yml)):
Docker build, 90 pytest tests, and two Docker smoke steps that assert on the exact
expected output. Documentation is deployed to GitHub Pages on every push to `main`
([`.github/workflows/docs-deploy.yml`](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/.github/workflows/docs-deploy.yml)).

## Project structure

```
.
├── Dockerfile
├── requirements.txt          # pytest==9.2.0 (pinned)
├── examples/
│   └── mission.txt           # bundled example input
├── src/
│   ├── mission_control.py    # CLI entry point, parser, formatter
│   ├── navigation.py         # Rover, turn functions, command execution
│   └── terrain.py            # Grid, obstacle map, edge wrapping
├── tests/
│   ├── test_infra.py
│   ├── test_mission_control.py
│   ├── test_navigation.py
│   ├── test_smoke.py
│   └── test_terrain.py
├── docs/
│   ├── architecture/         # arc42 chapters 01-12 + C4 diagrams
│   └── user-stories/         # story bundles by domain
├── .github/
│   └── workflows/
│       ├── ci.yml
│       └── docs-deploy.yml
└── .kiro/
    └── agents/               # Kiro agent definitions
```

## Author

**Aleksandar Antonić** — GitHub: [@antonic00](https://github.com/antonic00)

## License

MIT — see [LICENSE](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/blob/main/LICENSE).
