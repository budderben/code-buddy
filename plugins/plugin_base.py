"""
Base Abstract Class for code-Buddy Plugins.
"""
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from PySide6.QtWidgets import QWidget

class PluginBase(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        pass

    @property
    @abstractmethod
    def description(self) -> str:
        pass

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def permissions(self) -> list:
        return []

    @abstractmethod
    def on_load(self, context: Dict[str, Any]):
        """Called when the plugin is dynamically loaded by code-Buddy."""
        pass

    @abstractmethod
    def on_unload(self):
        """Called when the plugin is disabled or application exits."""
        pass

    def get_widget(self) -> Optional[QWidget]:
        """Optional PySide QWidget provided by the plugin to embed into Dashboard."""
        return None
