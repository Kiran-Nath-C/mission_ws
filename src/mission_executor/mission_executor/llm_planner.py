import ollama
import json
from .validator import MissionPlan

SYSTEM_PROMPT = """You convert operator instructions into robot mission plans.
Known locations: home=(0,0). The operating area is a 5x5m square from (-2,-2) to (2,2).
The robot CANNOT reach any location outside this 5x5m area.

Example of a request you CANNOT fulfill:
User: "Go check the building 3 kilometers north."
You must respond: {"mission_type": "unknown", "loop_count": 1, "speed_m_s": 0.5, "waypoints": [], "needs_clarification": true}

Example of a request you CAN fulfill:
User: "Patrol a loop twice."
You must respond with real waypoints inside (-2,-2) to (2,2), needs_clarification: false.

Rule: if the target is outside the 5x5m area, or not home, or not a described loop/patrol
inside the area, always return needs_clarification=true and empty waypoints. Never
substitute home or any other location as a stand-in.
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