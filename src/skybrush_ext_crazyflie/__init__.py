"""Extension that adds support for Crazyflie drones."""

from .config import CrazyflieDronesExtensionConfig as schema
from .extension import CrazyflieDronesExtension as construct

__all__ = ("construct", "optional_dependencies", "schema", "tags")

description = "Support for Crazyflie drones"
"""The description of the extension that appears on the Skybrush server UI"""

dependencies = ("signals", "show", "lps")
"""List of the names of other extensions that this extension depends on."""

optional_dependencies = {
    "rc": "allows one to control a Crazyflie drone with a remote controller"
}
"""Extensions that this extension can use if they are loaded, along with the
reason for using them.
"""

tags = ("indoor",)
"""List of tags that may be shown on the Skybrush server UI next to the
extension.
"""
