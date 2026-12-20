"""Adaptive scheduling: choose when to interrupt traffic so a pedestrian crosses safely.

Cost of starting the interruption at time s =
    vehicles delayed (forecast density over the red window)  +  W_PED * extra pedestrian waiting
with a hard cap: the pedestrian green must start before first_request + MAX_WAIT_S.
"""
from dataclasses import dataclass


@dataclass
class Plan:
    start: float      # when vehicles first see AMBER
    reason: str


def plan_window(now, first_req, last_cross_end, forecast, cfg):
    """forecast[k] = predicted arrivals per 10 s, k seconds after `now` (k = 0 .. HORIZON-1)."""
    lead = cfg.AMBER_S + cfg.ALL_RED_S
    dur = lead + cfg.crossing_s
    earliest = max(now, last_cross_end + cfg.MIN_VEH_GREEN_S)
    latest = max(now, first_req + cfg.MAX_WAIT_S - lead)
    if earliest >= latest:
        return Plan(latest, "max-wait cap")

    best_s, best_j = earliest, None
    s = earliest
    while s <= latest + 1e-6:
        k0 = min(int(s - now), len(forecast) - 1)
        window = forecast[k0:int(s - now + dur)] or [forecast[-1]]
        vehicles_delayed = cfg.W_VEHICLE * (sum(window) / len(window)) / 10.0 * dur
        j = vehicles_delayed + cfg.W_PED * (s - earliest)
        if best_j is None or j < best_j - 1e-9:
            best_s, best_j = s, j
        s += 1.0
    reason = "earliest feasible window" if best_s <= earliest + 0.5 else "lull in traffic found"
    return Plan(best_s, reason)
