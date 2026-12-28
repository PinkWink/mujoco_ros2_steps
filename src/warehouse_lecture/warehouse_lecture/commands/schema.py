"""RobotCommand schema (pydantic) shared by the executor and the Task Manager.

The pydantic model fixes the field names and types; ``validate_world()`` then checks the
*meaning* against the world (known places, objects, poses) and fills defaults, which a
JSON schema cannot do. ``to_msg``/``from_msg`` convert to warehouse_interfaces/RobotCommand.
"""

from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field
from warehouse_interfaces.msg import KeyValue, RobotCommand as RobotCommandMsg

# PinkLAB booth (RoboWorld 2026): three cups and the places in src/warehouse_lecture/worlds/locations.yaml.
# The name PARCELS is kept from the lecture code: here it is the list of things the robot can carry (cups).
PARCELS = ("cup_pink", "cup_blue", "cup_yellow")
FIND_TARGETS = ("person",) + PARCELS
ARM_POSES = ("ready", "hands_up", "transport", "home")
GRIPPER = ("open", "close")
STATIONS = ("drinks", "consult_1", "consult_2")          # where the robot can dock, pick and place
PLACE_NAME = {"home": "the home position", "drinks": "the drinks stand", "consult_1": "consult table 1", "consult_2": "consult table 2",
              "info": "the info desk", "table_a": "table A", "table_b": "table B", "pharmacy": "the pharmacy",
              "classroom_1": "classroom 1", "classroom_2": "classroom 2", "entrance": "the entrance", "pole": "the banner pole"}
TARGET_NAME = {"cup_pink": "the pink cup", "cup_blue": "the blue cup", "cup_yellow": "the yellow cup", "person": "a person"}


class Intent(str, Enum):
    move_object = "move_object"
    go_to = "go_to"
    find = "find"
    report = "report"
    answer = "answer"
    arm_pose = "arm_pose"
    gripper = "gripper"
    stop = "stop"


class Place(str, Enum):
    none = ""
    home = "home"
    drinks = "drinks"
    consult_1 = "consult_1"
    consult_2 = "consult_2"
    info = "info"
    table_a = "table_a"
    table_b = "table_b"
    pharmacy = "pharmacy"
    classroom_1 = "classroom_1"
    classroom_2 = "classroom_2"
    entrance = "entrance"
    pole = "pole"


class Attributes(BaseModel):
    helmet: Optional[str] = Field(None, description='"true" or "false"')
    vest: Optional[str] = Field(None, description="orange | green | none")


class RobotCommand(BaseModel):
    """One structured command. Field names match warehouse_interfaces/RobotCommand."""

    intent: Intent
    target: str = Field("", description="object (cup_pink, ...), person, arm pose (ready, hands_up, transport, home) or gripper (open, close)")
    source: Place = Place.none
    destination: Place = Place.none
    attributes: Attributes = Field(default_factory=Attributes)
    reply: str = Field("", description="one sentence for the user (also a question back or a refusal)")

    # --- semantic validation ------------------------------------------------
    def validate_world(self):
        """Fill defaults and return a list of problems (empty = executable)."""
        problems = []
        i = self.intent
        if i == Intent.move_object:
            if self.target not in PARCELS:
                problems.append(f"no cup chosen to move: {self.target!r} (cup_pink/blue/yellow)")
            if self.source == Place.none:
                self.source = Place.drinks
            if self.destination == Place.none:
                problems.append("no destination chosen for the cup")
            elif self.source.value not in STATIONS or self.destination.value not in STATIONS:
                problems.append("cups can only be moved between the drinks stand, consult table 1 and consult table 2")
            if self.source == self.destination:
                problems.append("the source station and the destination station are the same")
        elif i == Intent.go_to:
            if self.destination == Place.none:
                problems.append("no destination")
        elif i == Intent.find:
            if self.target not in FIND_TARGETS:
                problems.append(f"no target chosen to find: {self.target!r}")
        elif i == Intent.arm_pose:
            if self.target not in ARM_POSES:
                problems.append(f"unknown arm pose {self.target!r} ({', '.join(ARM_POSES)})")
        elif i == Intent.gripper:
            if self.target not in GRIPPER:
                problems.append(f"the gripper only takes open/close: {self.target!r}")
        return problems

    def attribute_dict(self):
        return {k: v for k, v in self.attributes.model_dump().items() if v}

    # --- ROS conversion -----------------------------------------------------
    def to_msg(self, utterance="", request_id=""):
        msg = RobotCommandMsg()
        msg.request_id, msg.intent, msg.target = request_id, self.intent.value, self.target
        msg.source, msg.destination, msg.utterance = self.source.value, self.destination.value, utterance
        msg.params = [KeyValue(key=k, value=str(v)) for k, v in self.attribute_dict().items()]
        if self.reply:
            msg.params.append(KeyValue(key="reply", value=self.reply))
        return msg

    @classmethod
    def from_msg(cls, msg):
        params = {kv.key: kv.value for kv in msg.params}
        return cls(intent=Intent(msg.intent), target=msg.target, source=Place(msg.source or ""), destination=Place(msg.destination or ""),
                   attributes=Attributes(helmet=params.get("helmet"), vest=params.get("vest")), reply=params.get("reply", ""))

    def describe(self):
        """Short description for logs and confirmations."""
        t = TARGET_NAME.get(self.target, self.target)
        if self.intent == Intent.move_object:
            return f"Move {t} from {self.source.value} to {self.destination.value}"
        if self.intent == Intent.go_to:
            return f"Go to {self.destination.value}"
        if self.intent == Intent.find:
            return f"Find {t} {self.attribute_dict() or ''}".strip()
        return f"{self.intent.value} {self.target}".strip()
