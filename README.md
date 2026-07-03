# Prompt-to-Robot Mission Pipeline — Demo Instructions

Pipeline: **Prompt → LLM (Qwen3 via Ollama) → Validated Mission JSON (Pydantic) → Deterministic Executor
(ROS 2 / Nav2) → Simulator (Gazebo, TurtleBot3)**

---

## 1. Prerequisites on the examiner's machine

- Linux with Docker installed (`docker --version`)
- An X server (any standard Linux desktop already has one) — needed so Gazebo/RViz GUIs can display
  from inside the container
- [Ollama](https://ollama.com/download) installed **on the host** (not inside Docker):
  ```bash
  curl -fsSL https://ollama.com/install.sh | sh
  ollama pull qwen3:4b
  ollama serve   # leave running in its own terminal
  ```
  We keep Ollama on the host rather than inside the container so the (multi-GB) model doesn't need to
  be baked into the Docker image, and so it can be swapped/upgraded independently.

## 2. Build the image

```bash
git clone <this repo>
cd <this repo>
docker build -t mission-pipeline .
```

## 3. Allow the container to use your display (one-time per session)

```bash
xhost +local:docker
```

## 4. Run the container

```bash
docker run -it --rm \
    --network host \
    --env DISPLAY=$DISPLAY \
    --volume /tmp/.X11-unix:/tmp/.X11-unix \
    --add-host=host.docker.internal:host-gateway \
    mission-pipeline
```

`--network host` lets the container reach Ollama on the host at `localhost:11434` (Linux Docker doesn't
route `host.docker.internal` the same way Docker Desktop does, so host networking is the most reliable
option here).

## 5. Inside the container — launch the simulator

```bash
ros2 launch nav2_bringup tb3_simulation_launch.py use_sim_time:=True
```
Wait for `Nav2 is ready for use!` in the log (typically 20-40s on first launch).

## 6. In a second terminal into the same container

```bash
docker exec -it <container_id> bash
ros2 run mission_executor mission_runner
```
You'll be prompted: `Enter the action:` — type a natural-language instruction, e.g.:
```
Patrol a small square loop twice, stay slow.
```
Watch the Gazebo window: the robot should drive the loop and return home.

## 7. Demonstrating the safety guardrail (the important part)

Try a request that should be rejected before reaching the robot:
```
Loop 500 times as fast as possible.
```
Expected output: a `MISSION REJECTED` message with the specific reason, and **no robot motion** in
Gazebo. This is the core evidence that the LLM never controls the robot directly — see
`ARCHITECTURE.md` for why.

## 8. Known issues / things that look like bugs but aren't

- **"Timed out waiting for transform from base_link to odom"** for the first ~10-20s of a fresh
  launch — this is normal Gazebo/Nav2 startup race, not an error, as long as it resolves once the
  robot model finishes spawning.
- **Gazebo model loading hangs on "Getting models from [...]"** — this happens if
  `GAZEBO_MODEL_DATABASE_URI` isn't disabled; already set in this image's `Dockerfile`, but if running
  outside Docker, set `export GAZEBO_MODEL_DATABASE_URI=""` and ensure `GAZEBO_MODEL_PATH` includes
  both `/usr/share/gazebo-11/models` and TurtleBot3's model directory.
- **Ollama connection refused** — confirm `ollama serve` is running on the host before starting the
  container, and that you used `--network host`.

## 9. Project structure

```
src/mission_executor/
├── mission_executor/
│   ├── hardcoded_loop.py   # Phase 2: waypoint loop, no LLM/validation (kept for demonstration)
│   ├── validator.py         # Mission JSON schema + safety/guardrail checks
│   ├── llm_planner.py       # Prompt -> LLM (Ollama/Qwen3) -> raw JSON
│   └── mission_runner.py    # Full pipeline: prompt -> plan -> validate -> execute
├── package.xml
└── setup.py
```

See `ARCHITECTURE.md` for the full design rationale and `CITATIONS.md` for third-party sources used.
