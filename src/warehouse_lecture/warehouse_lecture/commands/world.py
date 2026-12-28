"""WorldState: what the robot believes about the cups and who sits where (PinkLAB booth).

Whoever writes a plan cannot see the booth. WorldState keeps one line per cup (and the guests at the
consult tables), checks a plan before it runs, and is updated from the Task Manager result (only the
steps that actually finished change the belief).

    world = WorldState()                      # all three cups on the drinks stand
    world.check(plan)                         # [] or ["the pink cup is at consult table 1 (plan: pick it up at the drinks stand)"]
    world.apply(plan, result.steps_done, result.success)
"""

from .plan import StepAction
from .schema import PARCELS, PLACE_NAME, TARGET_NAME

HELD = "held"          # in the gripper
UNKNOWN = "unknown"    # a pick/place failed half-way: look before trusting the belief


# Who sits at the consult tables (booth design + robotworld scenario.yaml).
GUESTS = {
    "consult_1": "a man in a pink sweatshirt (inner table)",
    "consult_2": "a woman guest in a white top (table near the entrance)",
}


class WorldState:
    def __init__(self, parcels=None, guests=None):
        self.parcels = dict(parcels or {p: "drinks" for p in PARCELS})
        self.guests = dict(GUESTS if guests is None else guests)
        self.history = []     # (before, after) per executed plan

    # --- the belief ------------------------------------------------------------
    def where(self, parcel):
        return self.parcels.get(parcel, UNKNOWN)

    def describe(self):
        """One line, e.g. 'the pink cup: consult table 1 · the blue cup: the drinks stand · the yellow cup: the drinks stand'"""
        return " · ".join(f"{TARGET_NAME[p]}: {self._ko(loc)}" for p, loc in self.parcels.items())

    # --- before running -----------------------------------------------------
    def check(self, plan):
        """Problems between the plan and the belief (empty = consistent). The facts are checked here,
        in code: wrong source, and a cup that is already at the destination."""
        problems, belief = [], dict(self.parcels)
        held = next((p for p, loc in belief.items() if loc == HELD), None)
        origin = {}
        for step in plan.steps:
            if step.action == StepAction.pick:
                loc = belief.get(step.target, UNKNOWN)
                origin[step.target] = loc
                if loc not in (step.location.value, UNKNOWN, HELD):
                    origin[step.target] = "wrong_source"
                    problems.append(f"{TARGET_NAME.get(step.target, step.target)} is at {self._ko(loc)} "
                                    f"(plan: pick it up at {self._ko(step.location.value)})")
                belief[step.target], held = HELD, step.target
            elif step.action == StepAction.place and held:
                if belief.get(held) == HELD and self.parcels.get(held) == step.location.value:
                    if origin.get(held) == "wrong_source":
                        problems.pop()      # say the simpler thing instead
                    problems.append(f"{TARGET_NAME.get(held, held)} is already at {self._ko(step.location.value)}")
                belief[held], held = step.location.value, None
        return problems

    # --- after running ------------------------------------------------------
    def apply(self, plan, steps_done, success):
        """Replay the finished steps. A failed pick/place leaves that cup UNKNOWN."""
        before = dict(self.parcels)
        held = next((p for p, loc in self.parcels.items() if loc == HELD), None)
        for i, step in enumerate(plan.steps):
            if i < steps_done:
                if step.action == StepAction.pick and step.target in self.parcels:
                    self.parcels[step.target], held = HELD, step.target
                elif step.action == StepAction.place and held:
                    self.parcels[held], held = step.location.value, None
            elif i == steps_done and not success:
                if step.action == StepAction.pick and step.target in self.parcels:
                    self.parcels[step.target] = UNKNOWN
                elif step.action == StepAction.place and held:
                    self.parcels[held] = UNKNOWN
                break
        self.history.append((before, dict(self.parcels)))
        return self.parcels

    @staticmethod
    def _ko(loc):
        return {HELD: "the gripper (held)", UNKNOWN: "unknown (needs checking)"}.get(loc, PLACE_NAME.get(loc, loc))
