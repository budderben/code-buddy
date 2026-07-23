"""
Multi-Character Companion Engine for code-Buddy Desktop Pet.
Supports 9 unique companions:
1. Robot (code-Buddy)
2. Cat (Milo)
3. Dog (Barkley)
4. Fox (Vixen)
5. Penguin (Pingu)
6. Owl (Athena)
7. Dragon (Ignis)
8. Chibi Programmer (Linus)
9. Floating AI Orb (Aether)
"""
from typing import Dict, Any, List

AVAILABLE_CHARACTERS = {
    "robot": {
        "id": "robot",
        "name": "code-Buddy",
        "species": "Robot",
        "primary_color": "#7C3AED",
        "eye_color": "#34D399",
        "personality": "Logical, helpful, tech-savvy",
        "default_voice": "robot_voice",
        "hat": "Antenna",
        "accessory": "Code Badge"
    },
    "cat": {
        "id": "cat",
        "name": "Milo",
        "species": "Cat",
        "primary_color": "#F59E0B",
        "eye_color": "#10B981",
        "personality": "Playful, curious, sleepy during breaks",
        "default_voice": "cat_voice",
        "hat": "Cat Ears",
        "accessory": "Fish Snack"
    },
    "dog": {
        "id": "dog",
        "name": "Barkley",
        "species": "Dog",
        "primary_color": "#3B82F6",
        "eye_color": "#FBBF24",
        "personality": "Loyal, encouraging, highly energetic",
        "default_voice": "dog_voice",
        "hat": "Cap",
        "accessory": "Tennis Ball"
    },
    "fox": {
        "id": "fox",
        "name": "Vixen",
        "species": "Fox",
        "primary_color": "#EF4444",
        "eye_color": "#6366F1",
        "personality": "Clever, quick-witted, strategic",
        "default_voice": "fox_voice",
        "hat": "Glasses",
        "accessory": "Scarf"
    },
    "penguin": {
        "id": "penguin",
        "name": "Pingu",
        "species": "Penguin",
        "primary_color": "#06B6D4",
        "eye_color": "#EC4899",
        "personality": "Cool, composed, steady focus companion",
        "default_voice": "penguin_voice",
        "hat": "Beanie",
        "accessory": "Bowtie"
    },
    "owl": {
        "id": "owl",
        "name": "Athena",
        "species": "Owl",
        "primary_color": "#8B5CF6",
        "eye_color": "#F59E0B",
        "personality": "Wise, studious, night-owl researcher",
        "default_voice": "owl_voice",
        "hat": "Graduation Cap",
        "accessory": "Book"
    },
    "dragon": {
        "id": "dragon",
        "name": "Ignis",
        "species": "Dragon",
        "primary_color": "#DC2626",
        "eye_color": "#FACC15",
        "personality": "Bold, fierce problem solver",
        "default_voice": "dragon_voice",
        "hat": "Crown",
        "accessory": "Fire Aura"
    },
    "chibi": {
        "id": "chibi",
        "name": "Linus",
        "species": "Chibi Programmer",
        "primary_color": "#10B981",
        "eye_color": "#3B82F6",
        "personality": "Passionate developer, coffee lover",
        "default_voice": "chibi_voice",
        "hat": "Headphones",
        "accessory": "Coffee Cup"
    },
    "orb": {
        "id": "orb",
        "name": "Aether",
        "species": "Floating AI Orb",
        "primary_color": "#6366F1",
        "eye_color": "#38BDF8",
        "personality": "Futuristic, serene, ambient AI energy",
        "default_voice": "orb_voice",
        "hat": "Energy Halo",
        "accessory": "Orbit Ring"
    }
}

class CharacterManager:
    def __init__(self, db_manager=None):
        self.db = db_manager
        self.active_character_id = "robot"

    def get_character_list(self) -> List[Dict[str, Any]]:
        """Return list of all available pet companions."""
        return list(AVAILABLE_CHARACTERS.values())

    def get_active_character(self) -> Dict[str, Any]:
        """Return data dict of active companion."""
        return AVAILABLE_CHARACTERS.get(self.active_character_id, AVAILABLE_CHARACTERS["robot"])

    def set_active_character(self, character_id: str) -> bool:
        """Switch active companion instantly."""
        if character_id in AVAILABLE_CHARACTERS:
            self.active_character_id = character_id
            if self.db:
                self.db.update_setting("active_character", character_id)
            return True
        return False
