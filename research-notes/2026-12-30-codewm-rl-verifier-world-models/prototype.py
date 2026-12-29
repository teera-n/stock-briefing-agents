def simulate_world_state(state_init, actions):
    current = dict(state_init)
    trajectory = [dict(current)]
    for act in actions:
        if act == "increment":
            current["val"] = current.get("val", 0) + 1
        elif act == "reset":
            current["val"] = 0
        trajectory.append(dict(current))
    return trajectory

def score_simulation(trajectory, rare_target):
    found = any(item.get("val", 0) >= rare_target for item in trajectory)
    coverage_score = 1.0 if found else 0.0
    return {
        "trajectory_length": len(trajectory),
        "rare_event_covered": found,
        "score": coverage_score
    }

