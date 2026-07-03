from pydantic import BaseModel, ValidationError, confloat, conint
from typing import List
from enum import Enum

class Action(str, Enum):
    goto_waypoint = "goto_waypoint"
    return_to_home = "return_to_home"

class Waypoint(BaseModel):
    seq: conint(ge=0)
    x: confloat(ge=-50, le=50)
    y: confloat(ge=-50, le=50)
    action: Action = Action.goto_waypoint

class MissionPlan(BaseModel):
    mission_type: str
    loop_count: conint(ge=1, le=10)
    speed_m_s: confloat(gt=0, le=2)
    waypoints: List[Waypoint]
    needs_clarification: bool = False

# --- Safety config, independent of anything the LLM claims ---
FENCE = {"x_min": -2.0, "x_max": 2.0, "y_min": -2.0, "y_max": 2.0}
MAX_LEG_METERS = 6.0

def validate_plan(raw_json: dict) -> MissionPlan:
    """Raises ValueError with a human-readable reason on any rejection.
    Returns a validated MissionPlan only if every check passes."""

    # Layer A: structural validation (types, ranges, required fields, enums)
    try:
        plan = MissionPlan(**raw_json)
    except ValidationError as e:
        raise ValueError(f"STRUCTURAL REJECTION: {e}")

    # Layer B: semantic / safety checks
    errors = []

    if plan.needs_clarification:
        errors.append("plan flagged needs_clarification; cannot execute without operator input")

    if not plan.waypoints:
        errors.append("mission has zero waypoints")

    for wp in plan.waypoints:
        if not (FENCE["x_min"] <= wp.x <= FENCE["x_max"] and
                FENCE["y_min"] <= wp.y <= FENCE["y_max"]):
            errors.append(f"waypoint {wp.seq} ({wp.x},{wp.y}) is outside the geofence {FENCE}")

    for a, b in zip(plan.waypoints, plan.waypoints[1:]):
        dist = ((a.x - b.x) ** 2 + (a.y - b.y) ** 2) ** 0.5
        if dist > MAX_LEG_METERS:
            errors.append(f"leg {a.seq}->{b.seq} is {dist:.1f}m, exceeds {MAX_LEG_METERS}m sanity limit")

    if errors:
        raise ValueError("SEMANTIC REJECTION:\n  " + "\n  ".join(errors))

    return plan


# if __name__ == "__main__":
#     test_cases = [
#         ("valid plan", {
#             "mission_type": "loop_patrol", "loop_count": 2, "speed_m_s": 0.3,
#             "waypoints": [
#                 {"seq": 0, "x": 1.0, "y": 0.0}, {"seq": 1, "x": 1.0, "y": 1.0},
#                 {"seq": 2, "x": 0.0, "y": 1.0}, {"seq": 3, "x": 0.0, "y": 0.0},
#             ], "needs_clarification": False
#         }),
#         ("waypoint outside geofence", {
#             "mission_type": "loop_patrol", "loop_count": 1, "speed_m_s": 0.3,
#             "waypoints": [{"seq": 0, "x": 45.0, "y": 0.0}], "needs_clarification": False
#         }),
#         ("loop_count too high (structural)", {
#             "mission_type": "loop_patrol", "loop_count": 500, "speed_m_s": 0.3,
#             "waypoints": [{"seq": 0, "x": 1.0, "y": 0.0}], "needs_clarification": False
#         }),
#         ("hallucinated huge leg distance", {
#             "mission_type": "loop_patrol", "loop_count": 1, "speed_m_s": 0.3,
#             "waypoints": [{"seq": 0, "x": 0.0, "y": 0.0}, {"seq": 1, "x": 1.9, "y": 1.9}, {"seq": 2, "x": -1.9, "y": -1.9}],
#             "needs_clarification": False
#         }),
#         ("flagged as ambiguous", {
#             "mission_type": "loop_patrol", "loop_count": 1, "speed_m_s": 0.3,
#             "waypoints": [], "needs_clarification": True
#         }),
#     ]

#     for name, raw in test_cases:
#         print(f"\n--- {name} ---")
#         try:
#             plan = validate_plan(raw)
#             print(f"ACCEPTED: {plan.mission_type}, {len(plan.waypoints)} waypoints, loop={plan.loop_count}")
#         except ValueError as e:
#             print(f"REJECTED: {e}")