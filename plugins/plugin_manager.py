"""
Dynamic Plugin Manager for code-Buddy.
Scans, instantiates, and manages plugin lifecycles.
"""
import os
import importlib.util
from typing import List, Dict, Any
from .plugin_base import PluginBase

class PluginManager:
    def __init__(self, plugin_dir: str = "plugins"):
        self.plugin_dir = plugin_dir
        self.plugins: Dict[str, PluginBase] = {}

    def discover_and_load(self, context: Dict[str, Any]):
        """Scan directory and load all valid plugins."""
        if not os.path.exists(self.plugin_dir):
            return

        for root, dirs, files in os.walk(self.plugin_dir):
            for file in files:
                if file.endswith("_plugin.py") and not file.startswith("__"):
                    full_path = os.path.join(root, file)
                    self._load_plugin_from_file(full_path, context)

    def _load_plugin_from_file(self, file_path: str, context: Dict[str, Any]):
        try:
            module_name = os.path.basename(file_path)[:-3]
            spec = importlib.util.spec_from_file_location(module_name, file_path)
            if spec and spec.loader:
                mod = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(mod)

                for item_name in dir(mod):
                    item = getattr(mod, item_name)
                    if isinstance(item, type) and issubclass(item, PluginBase) and item is not PluginBase:
                        instance = item()
                        instance.on_load(context)
                        self.plugins[instance.name] = instance
        except Exception as e:
            print(f"[Plugin Error] Failed to load {file_path}: {e}")

    def unload_all(self):
        for name, plugin in self.plugins.items():
            try:
                plugin.on_unload()
            except Exception:
                pass
        self.plugins.clear()
