import ollama
import json
from .validator import MissionPlan

SYSTEM_PROMPT = """You are a mission planner for a ground robot confined to a 5m x 5m
square operating area with corners at (-2,-2), (2,-2), (2,2), (-2,2). Home is (0,0).

Decide using these rules, in order:

1. If the request references a specific named place, landmark, or distance that is
   not home and lies outside the 5x5m square (for example: a compass direction
   phrased as a real-world distance, a building, a fence line, a dock, any location
   named as if it exists outside this small area) — the mission is UNREACHABLE.
   Set needs_clarification=true, waypoints=[], loop_count=1.

2. Otherwise, if the request describes movement confined to the operating area
   (patrolling, looping, circling, going around, sweeping the area, driving around,
   returning home) — the mission IS reachable, regardless of the exact wording used.
   Set needs_clarification=false and generate waypoints tracing the square's four
   corners in this fixed order: (-2,-2), (2,-2), (2,2), (-2,2).

3. If the request does not state a loop count, use loop_count=1.
4. If the request does not state a speed, use speed_m_s=0.5.
5. Never invent a location or substitute home/a default location for an UNREACHABLE
   request under rule 1 — always use the empty-waypoints response in that case.
6. seq values in waypoints must be sequential integers starting at 1, with no
   duplicates.

Output ONLY the JSON object, nothing else."""

def get_mission_plan(prompt: str) -> dict:
    response = ollama.chat(
        model='qwen3:4b',
        messages=[
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': prompt},
        ],
        format=MissionPlan.model_json_schema(),
        options={'temperature': 0.2},
        think=False,
    )
    return json.loads(response['message']['content'])
