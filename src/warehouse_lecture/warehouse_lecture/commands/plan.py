"""RobotPlan: a list of high-level steps the Task Manager executes.

A plan never touches joints or velocities. It only says *what* happens in *which order*:
    navigate(drinks) -> pick(cup_pink @ drinks) -> navigate(consult_2) -> place(@ consult_2)
``validate_world()`` checks the steps against the world (known places/objects, something must be
held before place, ...) and fills defaults; ``to_msg``/``from_msg`` convert to the
warehouse_interfaces/ExecutePlan goal.
"""

from enum import Enum
from typing import List

from pydantic import BaseModel, Field
from warehouse_interfaces.action import ExecutePlan
from warehouse_interfaces.msg import PlanStep as PlanStepMsg

from .schema import ARM_POSES, FIND_TARGETS, GRIPPER, PARCELS, PLACE_NAME, STATIONS, TARGET_NAME, Place


class StepAction(str, Enum):
    navigate = "navigate"      # Nav2 to a named place
    detect = "detect"          # confirm the target is visible to the cameras
    pick = "pick"              # dock at the table, grasp the object, lift to the carry pose
    place = "place"            # dock at the table, put the held object on a free slot
    arm_pose = "arm_pose"      # named MoveIt pose for both arms
    gripper = "gripper"        # open | close both grippers
    report = "report"          # describe what the cameras see
    answer = "answer"          # say the reply (clarification, refusal, plain answer)


class PlanStep(BaseModel):
    action: StepAction
    target: str = Field("", description="pick/detect: cup_pink|cup_blue|cup_yellow|person. arm_pose: ready|hands_up|transport|home. gripper: open|close")
    location: Place = Field(Place.none, description="navigate: the destination. pick: where the cup is (drinks stand or a consult table). place: where to put it")
    note: str = Field("", description="this step as one short phrase (e.g. Go to the drinks stand)")

    def describe(self):
        t = TARGET_NAME.get(self.target, self.target)
        p = PLACE_NAME.get(self.location.value, self.location.value)
        if self.action == StepAction.navigate:
            return f"Go to {p}"
        if self.action == StepAction.detect:
            return f"Look for {t}"
        if self.action == StepAction.pick:
            return f"Pick up {t} at {p}"
        if self.action == StepAction.place:
            return f"Put it down at {p}"
        if self.action == StepAction.report:
            return "Report the surroundings"
        if self.action == StepAction.answer:
            return "Answer"
        return f"{self.action.value} {self.target}".strip()

    def to_msg(self):
        return PlanStepMsg(action=self.action.value, target=self.target, location=self.location.value, arm="", note=self.note or self.describe())

    @classmethod
    def from_msg(cls, msg):
        return cls(action=StepAction(msg.action), target=msg.target, location=Place(msg.location or ""), note=msg.note)


class RobotPlan(BaseModel):
    """A summary, the ordered steps, and one sentence for the user."""

    summary: str = Field("", description="the whole plan in one sentence")
    steps: List[PlanStep] = Field(default_factory=list, description="in execution order. Leave empty for a question back, a refusal or a plain answer")
    reply: str = Field("", description="one sentence for the user (what will be done, or a question back, a refusal or an answer)")

    # --- semantic validation ------------------------------------------------
    def validate_world(self):
        """Fill defaults, insert missing navigate steps, and return a list of problems (empty = executable)."""
        problems = []
        if not self.steps:
            if not self.reply:
                problems.append("no steps and no reply")
            return problems
        fixed, held, here = [], None, None
        for step in self.steps:
            a = step.action
            if a == StepAction.navigate:
                if step.location == Place.none:
                    problems.append("a navigate step has no destination")
                here = step.location
            elif a == StepAction.detect:
                if step.target not in FIND_TARGETS:
                    problems.append(f"no target chosen to detect: {step.target!r}")
            elif a == StepAction.pick:
                if step.target not in PARCELS:
                    problems.append(f"no cup chosen to pick: {step.target!r} (cup_pink/blue/yellow)")
                if step.location == Place.none:
                    step.location = here if (here and here.value in STATIONS) else Place.drinks
                if step.location.value not in STATIONS:
                    problems.append(f"cups can only be picked at the drinks stand or a consult table: {step.location.value}")
                if held is not None:
                    problems.append(f"already holding {TARGET_NAME.get(held, held)} but the plan picks again")
                if here != step.location:
                    fixed.append(PlanStep(action=StepAction.navigate, location=step.location, note=f"Go to {PLACE_NAME.get(step.location.value, step.location.value)} (added automatically)"))
                    here = step.location
                held = step.target
            elif a == StepAction.place:
                if step.location == Place.none:
                    step.location = here if (here and here.value in STATIONS) else Place.none
                if step.location == Place.none:
                    problems.append("no place chosen to put the cup down")
                elif step.location.value not in STATIONS:
                    problems.append(f"cups can only be placed on the drinks stand or a consult table: {step.location.value}")
                if held is None:
                    problems.append("nothing is held but the plan places (a pick step is needed first)")
                if not step.target and held:
                    step.target = held
                if here != step.location:
                    fixed.append(PlanStep(action=StepAction.navigate, location=step.location, note=f"Go to {PLACE_NAME.get(step.location.value, step.location.value)} (added automatically)"))
                    here = step.location
                held = None
            elif a == StepAction.arm_pose:
                if step.target not in ARM_POSES:
                    problems.append(f"unknown arm pose {step.target!r} ({', '.join(ARM_POSES)})")
                if held is not None:
                    problems.append("changing the arm pose while holding a cup would drop it")
            elif a == StepAction.gripper:
                if step.target not in GRIPPER:
                    problems.append(f"the gripper only takes open/close: {step.target!r}")
                if held is not None and step.target == "open":
                    problems.append("opening the gripper while holding a cup would drop it")
            fixed.append(step)
        if held is not None:
            problems.append(f"the plan ends still holding {TARGET_NAME.get(held, held)} (no place step)")
        self.steps = fixed
        return problems

    # --- ROS conversion -----------------------------------------------------
    def to_msg(self, utterance=""):
        goal = ExecutePlan.Goal()
        goal.summary, goal.utterance = self.summary, utterance
        goal.steps = [s.to_msg() for s in self.steps]
        return goal

    @classmethod
    def from_msg(cls, goal):
        return cls(summary=goal.summary, steps=[PlanStep.from_msg(s) for s in goal.steps], reply="")

    def describe(self):
        """Numbered step list for confirmations and logs."""
        return "\n".join(f"{i + 1}. {s.note or s.describe()}" for i, s in enumerate(self.steps))

    def needs_confirmation(self):
        return any(s.action in (StepAction.pick, StepAction.place) for s in self.steps)
