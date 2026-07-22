"""
Plugins architecture package for dynamically loading third-party features and widgets into code-Buddy.
"""
from .plugin_base import PluginBase
from .plugin_manager import PluginManager

__all__ = ["PluginBase", "PluginManager"]
