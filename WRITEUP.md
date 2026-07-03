# Write-Up: Prompt-to-Robot Mission Pipeline

## 1. Approach and Architecture

### 1.1 Overview

```mermaid
flowchart LR
    A["Operator prompt\n(typed at runtime)"] --> B["LLM\nQwen3:4b via Ollama"]
    B --> C["Raw JSON\n(schema-constrained output)"]
    C --> D{"Validator\nvalidator.py"}
    D -- "ValueError + reason" --> E["MISSION REJECTED\nrobot never moves"]
    D -- "pass" --> F["Validated MissionPlan\n(Pydantic object)"]
    F --> G["Deterministic Executor\nmission_runner.py"]
    G --> H["Nav2 (BasicNavigator)\nfollowWaypoints / goToPose"]
    H --> I["Gazebo + TurtleBot3\n(simulator)"]
```

The system is built as three independently-testable stages, developed and verified in isolation before
being wired together — this was a deliberate build order, not an afterthought, and is the reason each
stage's failure modes are well understood (see §2).

### 1.2 Stage 1 — LLM interpreter (`llm_planner.py`)

The operator's natural-language prompt is sent to a **locally-hosted Qwen3:4b model via Ollama**, using
Ollama's `format=` parameter to constrain generation directly against the `MissionPlan` JSON schema
(Ollama's equivalent of tool-calling/structured output). The system prompt fixes the model's known
vocabulary — the operating area bounds, home location, and the rule that any request outside the known
area must set `needs_clarification: true` rather than inventing a substitute location.

**Design principle:** the LLM's output is *never trusted*. It is treated as an untrusted proposal, no
different in kind from user-typed JSON — the next stage checks it regardless of source.

### 1.3 Stage 2 — Validator (`validator.py`)

Two independent layers:

- **Structural** — a Pydantic model (`MissionPlan`, `Waypoint`, `Action` enum) enforces types, numeric
  ranges (`loop_count` 1-10, `speed_m_s` 0-2), and a fixed action vocabulary. Anything structurally
  malformed is rejected before semantic inspection even begins.
- **Semantic / safety** — independent of what the LLM claims, `validate_plan()` checks every waypoint
  against a hardcoded geofence, rejects unrealistically long legs between consecutive waypoints (a
  hallucinated-coordinate detector), and refuses to execute any plan the model itself flagged as
  `needs_clarification`.

A rejected plan raises a `ValueError` with a specific, human-readable reason and is never passed to the
executor — the robot does not move.

### 1.4 Stage 3 — Deterministic executor (`mission_runner.py`)

Once a `MissionPlan` passes validation, execution is entirely mechanical: iterate `loop_count` times,
call Nav2's `BasicNavigator.followWaypoints()` with the validated waypoint list each time, then
`goToPose()` back to home. No LLM call happens anywhere in this stage — given the same validated JSON,
this code produces the same command sequence every time, which is what makes it auditable.

### 1.5 Stage 4 — Simulator

ROS 2 Humble + Nav2 + Gazebo Classic 11, using ROBOTIS's TurtleBot3 "waffle" model and the
`turtlebot3_world` Gazebo world, brought up via the stock `nav2_bringup` launch file (unmodified).

---

## 2. Challenges Attempted and How They Were Solved

| Challenge | Symptom | Root Cause | Resolution |
|---|---|---|---|
| Costmap TF errors on launch | `Timed out waiting for transform from base_link to odom` | `TURTLEBOT3_MODEL` env var wasn't actually being exported (a stray `echo` in `.bashrc` printed the line instead of running it) | Fixed the `.bashrc` line; also disabled conda's auto-activating `base` env, which was shadowing ROS's Python environment |
| `spawn_entity` never completing | Same TF error persisted after the above fix | `gzserver` was hanging indefinitely on `Getting models from [http://models.gazebosim.org/]` — an online model-database lookup that stalls unreliably | Set `GAZEBO_MODEL_DATABASE_URI=""` to disable the online fallback |
| New errors after disabling the database | `Unable to find uri[model://turtlebot3_world]`, then `ground_plane`/`sun` | With the online fallback off, Gazebo needed the standard and TurtleBot3 models available **locally**, but `GAZEBO_MODEL_PATH` didn't include either directory | Added both `/usr/share/gazebo-11/models` and `/opt/ros/humble/share/turtlebot3_gazebo/models` to `GAZEBO_MODEL_PATH` |
| Local LLM inference crashing | `llama-server process has terminated: signal: killed` | Out-of-memory kill — `qwen3:8b` plus Chrome/VS Code/Gazebo left no free RAM on a 14GB machine | Diagnosed via `free -h` and `ps aux --sort=-%mem`; switched to `qwen3:4b`, closed unnecessary applications during test runs |


---


## 3. Cited Sources

See `CITATIONS.md` in this repository for the full table (repo URLs, licenses, exact usage). Summary:

- **ROS 2 Humble, Nav2, `nav2_simple_commander`** (Apache 2.0) — core middleware and navigation stack,
  used unmodified.
- **TurtleBot3 / `turtlebot3_simulations`** (ROBOTIS-GIT, Apache 2.0) — robot model and Gazebo world,
  used unmodified.
- **Gazebo Classic 11** (Apache 2.0) — simulator.
- **Ollama** (MIT) — local LLM serving and structured-output (`format=`) API.
- **Qwen3** (Apache 2.0, per model card) — the LLM used for prompt interpretation.
- **Pydantic** (MIT) — schema validation library underlying `validator.py`.

Original work: the `MissionPlan`/`Waypoint` schema and all semantic safety checks in `validator.py`;
the system prompt design and `get_mission_plan()` wrapper in `llm_planner.py`; the pipeline wiring and
rejection-handling logic in `mission_runner.py`.
