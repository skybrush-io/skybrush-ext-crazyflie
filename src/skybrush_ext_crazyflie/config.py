"""Configuration model of the Crazyflie extension."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from .crtp_extensions import FenceAction
from .types import ControllerType, PositioningSystemType

__all__ = ("CrazyflieDronesExtensionConfig", "FenceConfig")


ControllerSpec = Literal["none", "auto", "pid", "mellinger", "indi", "brescianini"]
"""Valid values of the ``controller`` configuration option."""

FenceActionSpec = Literal["none", "stopMotors", "shutdown"]
"""Valid values of the ``action`` option of the safety fence. The order of the
values must match the order of the members of `FenceAction`.
"""


class FenceConfig(BaseModel):
    """Configuration of the safety fence that is set up on each drone before a
    show.
    """

    enabled: bool = Field(
        default=True,
        title="Enabled",
        json_schema_extra={"format": "checkbox", "propertyOrder": 10},
    )

    distance: float = Field(
        default=1,
        ge=0,
        title="Safety fence distance, in meters",
        description=(
            "The distance between the bounding box of the trajectory and the "
            "safety fence. Recommended setting is at least 1 meter for "
            "Lighthouse positioning and at least 2 meters for UWB positioning. "
            "Zero turns off the safety fence even if it is otherwise enabled "
            "above."
        ),
        json_schema_extra={"propertyOrder": 1500},
    )

    action: FenceActionSpec = Field(
        default="none",
        title="Action taken when fence is breached",
        json_schema_extra={
            "options": {"enum_titles": [action.describe() for action in FenceAction]}
        },
    )

    @property
    def fence_action(self) -> FenceAction:
        """The action to take when the fence is breached, as a `FenceAction`."""
        return FenceAction.from_config_schema(self.action)


class CrazyflieDronesExtensionConfig(BaseModel):
    """Configuration model of the Crazyflie extension."""

    connections: list[str] = Field(
        default_factory=list,
        title="Connection URLs",
        json_schema_extra={"format": "table"},
    )

    controller: ControllerSpec = Field(
        default="none",
        title="Controller type",
        description=(
            "Specifies the controller to select on the drone after a show "
            "upload. This is an advanced option."
        ),
        json_schema_extra={
            "options": {
                "enum_titles": [
                    "Do not change the settings on the drone",
                    "Let the firmware select automatically",
                    "Use PID controller",
                    "Use Mellinger controller",
                    "Use INDI controller",
                    "Use Brescianini controller",
                ]
            },
            "propertyOrder": 2000,
        },
    )

    positioning: PositioningSystemType = Field(
        default=PositioningSystemType.UWB,
        title="Positioning system",
        description=(
            "Specifies the positioning system that the drones use. All drones "
            "are assumed to use the same positioning system."
        ),
        json_schema_extra={
            "options": {
                "enum_titles": [system.describe() for system in PositioningSystemType]
            }
        },
    )

    debug: bool = Field(
        default=False,
        title="Debug mode",
        json_schema_extra={"format": "checkbox", "propertyOrder": 2000},
    )

    fence: FenceConfig = Field(
        # A missing fence section turns off the fence. This is different from
        # an empty fence section, where the fence is enabled by default.
        default_factory=lambda: FenceConfig(enabled=False),
        title="Safety fence",
        description=(
            "Before a show, an axis-aligned safety fence can optionally be "
            "configured on each Crazyflie drone based on its own trajectory in "
            "the show, and a safety action may be taken by the drone when it "
            "detects that the fence has been breached."
        ),
    )

    id_format: str = Field(
        default="{0}",
        title="ID format",
        description=(
            "Python format string that determines the format of the IDs of the "
            "drones created by this extension."
        ),
    )

    status_interval: float = Field(
        default=0.5,
        ge=0.1,
        title="Interval between status packets",
        description=(
            "Length of the time interval between two consecutive attempts to "
            "retrieve status information from a Crazyflie show drone. E.g., "
            "0.5 = 0.5 seconds = two status reports per second."
        ),
    )

    takeoff_altitude: float = Field(
        default=1.0,
        ge=0.1,
        title="Takeoff altitude",
        description=(
            "Altitude that a drone should take off to when receiving a takeoff "
            "command without a specified altitude, in meters."
        ),
    )

    testing: bool = Field(
        default=False,
        title="Testing mode",
        description=(
            "Tick this checkbox to prevent the Crazyflie drones from starting "
            "their motors while testing a show file"
        ),
        json_schema_extra={"format": "checkbox", "propertyOrder": 2000},
    )

    @field_validator("controller", mode="before")
    @classmethod
    def _normalize_controller(cls, value: Any) -> Any:
        if isinstance(value, str):
            value = value.lower()
            if value == "autoselect":
                value = "auto"
        return value

    @field_validator("positioning", mode="before")
    @classmethod
    def _normalize_positioning(cls, value: Any) -> Any:
        return value.lower() if isinstance(value, str) else value

    @property
    def preferred_controller(self) -> ControllerType | None:
        """The controller to select on the drones after a show upload, or
        ``None`` if the extension should not change the controller.
        """
        if self.controller == "none":
            return None
        return ControllerType.from_json(self.controller)

    @classmethod
    def model_json_schema(cls, *args: Any, **kwds: Any) -> dict[str, Any]:
        # The configuration forms of the server do not resolve references.
        # Nested models and enums are therefore inlined in the schema.
        schema = super().model_json_schema(*args, **kwds)
        definitions = schema.pop("$defs", {})
        return _inline_references(schema, definitions)


def _inline_references(node: Any, definitions: dict[str, Any]) -> Any:
    """Replaces all ``$ref`` references to the given definitions in a JSON
    schema with the referenced definitions themselves.

    Keywords next to a ``$ref`` keyword override the corresponding keywords of
    the referenced definition.
    """
    if isinstance(node, list):
        return [_inline_references(item, definitions) for item in node]

    if not isinstance(node, dict):
        return node

    result: dict[str, Any] = {}
    ref = node.get("$ref")
    if isinstance(ref, str) and ref.startswith("#/$defs/"):
        definition = definitions[ref.removeprefix("#/$defs/")]
        result.update(_inline_references(definition, definitions))

    for key, value in node.items():
        if key != "$ref":
            result[key] = _inline_references(value, definitions)

    return result
