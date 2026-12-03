"""Tests for the configuration model of the `crazyflie` extension."""

import json
from typing import get_args

from pydantic import ValidationError
from pytest import mark, raises

from skybrush_ext_crazyflie.config import (
    CrazyflieDronesExtensionConfig,
    FenceActionSpec,
    FenceConfig,
)
from skybrush_ext_crazyflie.crtp_extensions import FenceAction
from skybrush_ext_crazyflie.fence import FenceConfiguration
from skybrush_ext_crazyflie.types import ControllerType, PositioningSystemType


def test_json_schema_has_no_references():
    schema = CrazyflieDronesExtensionConfig.model_json_schema()
    encoded = json.dumps(schema)
    assert "$ref" not in encoded
    assert "$defs" not in encoded


def test_json_schema_keeps_ui_hints_of_nested_fields():
    properties = CrazyflieDronesExtensionConfig.model_json_schema()["properties"]

    positioning = properties["positioning"]
    assert positioning["enum"] == [system.value for system in PositioningSystemType]
    assert positioning["default"] == "uwb"
    assert positioning["options"]["enum_titles"] == [
        system.describe() for system in PositioningSystemType
    ]

    fence = properties["fence"]["properties"]
    assert fence["enabled"]["format"] == "checkbox"
    assert fence["action"]["enum"] == ["none", "stopMotors", "shutdown"]
    assert fence["action"]["options"]["enum_titles"] == [
        action.describe() for action in FenceAction
    ]
    assert "default" not in properties["fence"]


def test_fence_action_values_match_fence_action_enum():
    assert get_args(FenceActionSpec) == (
        FenceAction.get_valid_string_values_in_config_schema()
    )


def test_defaults():
    config = CrazyflieDronesExtensionConfig.model_validate({})
    assert config.connections == []
    assert config.positioning is PositioningSystemType.UWB
    assert config.preferred_controller is None
    assert config.id_format == "{0}"
    assert config.status_interval == 0.5
    assert config.takeoff_altitude == 1.0
    assert not config.debug
    assert not config.testing


def test_missing_fence_section_disables_fence():
    config = CrazyflieDronesExtensionConfig.model_validate({})
    assert not config.fence.enabled


def test_empty_fence_section_enables_fence():
    config = CrazyflieDronesExtensionConfig.model_validate({"fence": {}})
    assert config.fence.enabled
    assert config.fence.distance == 1


@mark.parametrize(
    "value,expected",
    [
        ("none", None),
        ("auto", ControllerType.AUTO_SELECT),
        ("AutoSelect", ControllerType.AUTO_SELECT),
        ("pid", ControllerType.PID),
        ("Mellinger", ControllerType.MELLINGER),
        ("indi", ControllerType.INDI),
        ("brescianini", ControllerType.BRESCIANINI),
    ],
)
def test_preferred_controller(value: str, expected: ControllerType | None):
    config = CrazyflieDronesExtensionConfig.model_validate({"controller": value})
    assert config.preferred_controller is expected


@mark.parametrize(
    "config",
    [
        {"controller": "lqr"},
        {"positioning": "gps"},
        {"fence": {"action": "explode"}},
        {"fence": {"distance": -1}},
        {"status_interval": 0},
        {"takeoff_altitude": 0},
    ],
)
def test_invalid_configurations_are_rejected(config):
    with raises(ValidationError):
        CrazyflieDronesExtensionConfig.model_validate(config)


def test_fence_configuration_from_config():
    fence = FenceConfiguration.from_config(
        FenceConfig(enabled=True, distance=2.5, action="stopMotors")
    )
    assert fence.enabled
    assert fence.distance == 2.5
    assert fence.action is FenceAction.STOP_MOTORS


def test_disabled_fence_configuration_has_zero_distance():
    fence = FenceConfiguration.from_config(FenceConfig(enabled=False, distance=2.5))
    assert not fence.enabled
    assert fence.distance == 0
