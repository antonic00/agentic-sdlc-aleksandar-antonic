# 7. Deployment View

## 7.1 Deployment Environment

There is one deployment environment: a developer machine or CI runner that has
Docker installed. There is no staging environment, no cloud target, and no
orchestration layer. The Docker image is the only deployable artefact.

## 7.2 Docker Image

The image is built from a single-stage `Dockerfile` based on `python:3.12-slim`.

| Layer | Content |
|-------|---------|
| Base image | `python:3.12-slim` |
| `requirements.txt` | Copied and installed first (`pytest==9.2.0` pinned; no runtime dependencies) |
| `src/` | Application source: `mission_control.py`, `navigation.py`, `terrain.py` |
| `tests/` | pytest test modules |
| `examples/` | Bundled example missions, including `examples/mission.txt` |
| Default `CMD` | `python src/mission_control.py examples/mission.txt` — runs the simulator on the bundled example |

The default command runs the simulator on a bundled example file. No host files need to be mounted for the default run; `examples/` is copied into the image at build time. Running the test suite uses an explicit override command (`pytest tests/`), so CI and the pre-commit hook always pass that command explicitly rather than relying on the default.

## 7.3 Running the Simulator

```bash
# Build the image
docker build -t rover .

# Default run — executes the simulator on the bundled examples/mission.txt
docker run --rm rover

# Run the test suite explicitly (used by CI and the pre-commit hook)
docker run --rm rover pytest tests/

# Run the simulator with an operator-supplied file (bind mount, Linux/macOS)
docker run --rm \
  -v "$(pwd)/mission.txt:/data/mission.txt:ro" \
  rover \
  python src/mission_control.py /data/mission.txt
```

PowerShell equivalent of the bind-mount command:

```powershell
docker run --rm -v "${PWD}/mission.txt:/data/mission.txt:ro" rover python src/mission_control.py /data/mission.txt
```

The input file is bind-mounted read-only at `/data/mission.txt` inside the
container. The result is printed to stdout, which Docker forwards to the
terminal.

## 7.4 Dockerfile Structure

```dockerfile
FROM python:3.12-slim

WORKDIR /app

ENV PYTHONPATH=/app/src

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY src/ src/
COPY tests/ tests/
COPY examples/ examples/

CMD ["python", "src/mission_control.py", "examples/mission.txt"]
```

`requirements.txt` pins `pytest==9.2.0`. There are no other runtime or
build-time dependencies. `PYTHONPATH=/app/src` ensures that `import terrain`
and `import navigation` resolve correctly when running the simulator or pytest
from any working directory inside the container.

## 7.5 Why No Deployment Diagram

A C4 deployment diagram shows nodes (servers, containers, devices) and how
artefacts are deployed onto them. With a single Docker image running on a
single machine and no network topology, the diagram would show one node
containing one container — adding no information beyond what this chapter
states in prose. It is omitted.

## 7.6 Portability

The following measures ensure the image builds and runs identically on Linux,
macOS, and Windows (Intel or ARM), with no tools required beyond Git and
Docker:

- `requirements.txt` pins `pytest==9.2.0`, so every build resolves the same
  dependency regardless of when it runs.
- `.dockerignore` excludes `.git`, `.kiro`, caches, and documentation from
  the build context, keeping build times short and the layer hash stable.
- `.gitattributes` sets `* text=auto eol=lf`, which normalises line endings
  to LF on Windows clones and prevents CRLF from reaching scripts inside the
  Linux container.
- `examples/mission.txt` is copied into the image (see §7.4), so the default
  `docker run` needs no host files and works out of the box on any platform.
- CI includes a smoke step that runs `docker run --rm rover` and compares
  stdout with the expected output of `examples/mission.txt`. For the bundled
  example (grid `5 5`, obstacle `2 2`, rover `0 0 N`, commands `FFRFF`) the
  expected stdout is exactly:

  ```
  BLOCKED 2 2 E
  1 2 E
  ```

  This smoke step resolves TD-2 (see §11.2).
