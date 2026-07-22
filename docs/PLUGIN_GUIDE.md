# code-Buddy Plugin Development Guide

Creating custom plugins for code-Buddy is straightforward. Each plugin is a Python module located in `plugins/` that inherits from `PluginBase`.

## Example Plugin Template

Create a file named `plugins/my_custom_plugin.py`:

```python
from typing import Dict, Any, Optional
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout, QFrame
from plugins.plugin_base import PluginBase

class MyCustomPlugin(PluginBase):
    @property
    def name(self) -> str:
        return "My Custom Plugin"

    @property
    def description(self) -> str:
        return "Adds custom functionality to code-Buddy."

    def on_load(self, context: Dict[str, Any]):
        # context contains references to 'db', 'pet', etc.
        print(f"[{self.name}] Plugin loaded!")

    def on_unload(self):
        print(f"[{self.name}] Plugin unloaded!")

    def get_widget(self) -> Optional[QWidget]:
        panel = QFrame()
        layout = QVBoxLayout(panel)
        layout.addWidget(QLabel("Custom Plugin Card", panel))
        return panel
```
