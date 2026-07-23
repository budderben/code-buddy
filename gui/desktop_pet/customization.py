"""
Character Customization Engine for code-Buddy.
Provides name, voice, color palette, clothing, hat, glasses, accessory editing, and community pack import/export.
"""
import json
import zipfile
import os
from typing import Dict, Any

class CharacterCustomizer:
    def __init__(self, db_manager=None):
        self.db = db_manager

    def save_customization(self, character_id: str, custom_dict: Dict[str, Any]) -> bool:
        """Save character customization settings into DB."""
        if self.db:
            from database.models import CharacterProfile
            prof = CharacterProfile(
                character_id=character_id,
                name=custom_dict.get("name", "code-Buddy"),
                voice=custom_dict.get("voice", "default"),
                color_palette=custom_dict.get("color_palette", "purple"),
                accessories_json=json.dumps(custom_dict.get("accessories", {})),
                personality_traits=custom_dict.get("personality", "friendly"),
                walking_speed=float(custom_dict.get("walking_speed", 1.0)),
                animation_speed=float(custom_dict.get("animation_speed", 1.0))
            )
            self.db.save_character_profile(prof)
            return True
        return False

    def export_pack(self, output_zip_path: str, character_data: Dict[str, Any]) -> bool:
        """Export community character pack as a ZIP file."""
        try:
            meta_json = json.dumps(character_data, indent=2)
            with zipfile.ZipFile(output_zip_path, "w") as z:
                z.writestr("character_pack.json", meta_json)
            return True
        except Exception:
            return False

    def import_pack(self, zip_path: str) -> Dict[str, Any]:
        """Import community character pack ZIP file."""
        try:
            with zipfile.ZipFile(zip_path, "r") as z:
                if "character_pack.json" in z.namelist():
                    data = z.read("character_pack.json").decode("utf-8")
                    return json.loads(data)
            return {"success": False, "error": "Invalid character pack archive"}
        except Exception as e:
            return {"success": False, "error": str(e)}
