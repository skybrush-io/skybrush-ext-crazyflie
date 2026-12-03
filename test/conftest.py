"""Shared pytest fixtures for the unit tests."""

from flockwave.server.testing import RecordingMessageHub
from pytest import fixture


@fixture
def hub() -> RecordingMessageHub:
    """Message hub that records outbound messages instead of sending them."""
    return RecordingMessageHub()
