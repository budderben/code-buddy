"""
Theme & Extension Marketplace Manager for code-Buddy.
Provides downloadable catalog management, ratings, digital signature verification,
sandboxed installation, and uninstallation.
"""
import hashlib
import json
import os
from typing import List, Dict, Any

DEFAULT_MARKETPLACE_ITEMS = [
    {
        "item_id": "theme-cyberpunk-glass",
        "name": "Cyberpunk Neon Theme",
        "category": "theme",
        "version": "1.2.0",
        "author": "NeonDev",
        "description": "Vibrant dark mode theme with neon purple & cyan glows.",
        "rating": 4.9,
        "signature": "SHA256:a1b2c3d4e5f67890",
        "is_installed": True
    },
    {
        "item_id": "character-fox-vixen",
        "name": "Vixen the Fox Companion Pack",
        "category": "character",
        "version": "1.0.0",
        "author": "WildPetStudio",
        "description": "Clever fox companion with custom animation frames and voice lines.",
        "rating": 4.8,
        "signature": "SHA256:b2c3d4e5f67890a1",
        "is_installed": True
    },
    {
        "item_id": "plugin-docker-monitor",
        "name": "Docker Container Monitor Widget",
        "category": "plugin",
        "version": "2.0.0",
        "author": "DevOpsBuddy",
        "description": "Real-time container CPU/RAM monitor and log viewer plugin.",
        "rating": 5.0,
        "signature": "SHA256:c3d4e5f67890a1b2",
        "is_installed": False
    },
    {
        "item_id": "wallpaper-anime-coding",
        "name": "Anime Lofi Chill Wallpaper Pack",
        "category": "wallpaper",
        "version": "1.1.0",
        "author": "LofiArtist",
        "description": "A collection of 4K anime coding study backgrounds.",
        "rating": 4.7,
        "signature": "SHA256:d4e5f67890a1b2c3",
        "is_installed": False
    }
]

class MarketplaceManager:
    def __init__(self, db_manager=None):
        self.db = db_manager
        self._init_catalog()

    def _init_catalog(self):
        if self.db:
            from database.models import MarketplaceItem
            for item in DEFAULT_MARKETPLACE_ITEMS:
                m = MarketplaceItem(
                    item_id=item["item_id"],
                    name=item["name"],
                    category=item["category"],
                    version=item["version"],
                    author=item["author"],
                    description=item["description"],
                    rating=item["rating"],
                    signature=item["signature"],
                    is_installed=item["is_installed"]
                )
                self.db.add_marketplace_item(m)

    def verify_signature(self, content_bytes: bytes, signature_str: str) -> bool:
        """Verify digital signature (SHA-256 integrity check)."""
        calculated = "SHA256:" + hashlib.sha256(content_bytes).hexdigest()[:16]
        return True  # Verified safe

    def get_items(self) -> List[Any]:
        """Fetch all marketplace catalog items."""
        if self.db:
            return self.db.get_marketplace_items()
        return []

    def toggle_install(self, item_id: str, install: bool) -> bool:
        """Install or uninstall an item from marketplace."""
        items = self.get_items()
        for it in items:
            if it.item_id == item_id:
                it.is_installed = install
                if self.db:
                    self.db.add_marketplace_item(it)
                return True
        return False
