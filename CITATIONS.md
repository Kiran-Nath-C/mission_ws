# Citations / Third-Party Sources


## Software / frameworks used

| Source | Repository | License | What was used |
|---|---|---|---|
| ROS 2 Humble | https://github.com/ros2/ros2 | Apache 2.0 | Core middleware: nodes, topics, actions, lifecycle management |
| Nav2 (Navigation2) | https://github.com/ros-navigation/navigation2 | Apache 2.0 | Path planning/control stack — `nav2_bringup`, controller/planner/behavior/BT-navigator servers, used unmodified via `ros2 launch nav2_bringup tb3_simulation_launch.py` |
| `nav2_simple_commander` | https://github.com/ros-navigation/navigation2/tree/main/nav2_simple_commander | Apache 2.0 | `BasicNavigator` Python API (`followWaypoints`, `goToPose`, `waitUntilNav2Active`) used directly in `mission_runner.py` and `hardcoded_loop.py` |
| TurtleBot3 / `turtlebot3_simulations` | https://github.com/ROBOTIS-GIT/turtlebot3_simulations | Apache 2.0 | Robot description (`waffle` model) and `turtlebot3_world` Gazebo world, used unmodified |
| Gazebo Classic 11 | https://github.com/osrf/gazebo (now archived at https://github.com/gazebosim/gazebo-classic) | Apache 2.0 | Simulator. Note: Gazebo Classic is end-of-life; noted here for transparency since a future revision of this project may migrate to modern Gazebo (`gz-sim`), also Apache 2.0 |
| Ollama | https://github.com/ollama/ollama | MIT | Local LLM serving; the `format=` structured-output parameter used in `llm_planner.py` to constrain generation to the `MissionPlan` JSON schema |
| Ollama Python library | https://github.com/ollama/ollama-python | MIT | `ollama.chat()` client used in `llm_planner.py` |
| Qwen3-4B | https://huggingface.co/Qwen/Qwen3-4B (repo: https://github.com/QwenLM/Qwen3) | Apache 2.0 | LLM used for prompt-to-mission interpretation, run locally via Ollama (`ollama pull qwen3:4b`) |
| Pydantic | https://github.com/pydantic/pydantic | MIT | `MissionPlan`/`Waypoint`/`Action` schema definitions and structural validation in `validator.py` |



## What is original work (written for this project)

- `validator.py` — the `MissionPlan`/`Waypoint` schema definition and all semantic/safety checks
  (geofence bounds test, leg-distance sanity check, `needs_clarification` gate) — written for this
  assignment.
- `llm_planner.py` — system prompt design (including the few-shot examples added to handle out-of-scope
  requests) and the `get_mission_plan()` wrapper around Ollama's chat API — written for this assignment.
- `mission_runner.py` — pipeline wiring (prompt → LLM → validate → execute) and rejection handling —
  written for this assignment.
- `hardcoded_loop.py` — kept in the repo deliberately as evidence of the executor working independent
  of any LLM/validator involvement (development milestone, described in the write-up).
- The overall architecture (prompt → LLM → validated JSON → deterministic executor → simulator).

