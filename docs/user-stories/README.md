# User Stories — Mars Rover Simulator

## Story Inventory

Stories are written from the **Mission Operator's** perspective (§1.4).
The operator prepares an input file, runs the simulator, and reads the result.

### Pareto note

The kata produces 5 user stories. Strict 20% would be 1 story, which cannot
form a working MVP. The 3 CORE stories (60%) are the minimum set that lets the
operator complete a mission end-to-end: without all three the simulator either
produces no meaningful output (no movement logic), produces wrong output
(no obstacle handling), or cannot be invoked at all (no I/O layer).
The remaining 2 SUPPORTING stories extend correctness (edge wrapping) and
safety (error reporting). Docker deployment is not a separate story because
it is already covered by the Deployment INFRA sub-story in every bundle
(§7.2, §7.4, TC-5).

---

### CORE Stories — the minimum set for an end-to-end mission

| Story ID | Domain | Title | Rationale |
|----------|--------|-------|-----------|
| NAV-STORY-001 | Navigation | Move the rover on an obstacle-free grid | Covers R-1, R-3, R-5; the simulator's primary output; blocks every other story |
| NAV-STORY-002 | Navigation | Navigate the rover around obstacles | Covers R-2, R-4, A-3; obstacle handling is a primary kata requirement |
| MC-STORY-001 | Mission Control | Submit a mission via an input file and read the result on stdout | Covers R-6, A-4, ADR-003; without file I/O the operator cannot invoke the simulator |

### SUPPORTING Stories

| Story ID | Domain | Title | Why SUPPORTING |
|----------|--------|-------|----------------|
| TERRAIN-STORY-001 | Terrain | Navigate the rover across grid edges | Based on assumption A-1, not the kata spec; correctness extension |
| MC-STORY-002 | Mission Control | Receive a clear error when the input file is invalid | Quality/safety (A-5); MVP can demonstrate without it |

---

## Bundle Progress

| Story ID | Domain file | Bundle | Implementation |
|----------|-------------|--------|----------------|
| NAV-STORY-001 | [navigation.md](navigation.md) | ✅ Written | ✅ Implemented ([#13](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/pull/13)) |
| NAV-STORY-002 | [navigation.md](navigation.md) | ✅ Written | ✅ Implemented ([#17](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/pull/17)) |
| MC-STORY-001 | [mission-control.md](mission-control.md) | ✅ Written | ✅ Implemented ([#19](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/pull/19)) |
| TERRAIN-STORY-001 | [terrain.md](terrain.md) | ✅ Written | ✅ Implemented ([#21](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/pull/21)) |
| MC-STORY-002 | [mission-control.md](mission-control.md) | ✅ Written | ✅ Implemented ([#23](https://github.com/antonic00/agentic-sdlc-aleksandar-antonic/pull/23)) |

INFRA scenarios were regenerated for localhost Docker deployment in Module 6 (ADR-005, PR #15).

---

## Pareto Progress

📊 Pareto Progress: 3/3 core stories (100% of 20% core stories)
🎯 Core functionality coverage: ~100% of 80% target
