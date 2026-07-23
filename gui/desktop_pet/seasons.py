"""
Seasonal Animation Engine for code-Buddy Desktop Pet.
Renders ambient particle effects and festive accessory overlays based on season/holiday:
- Spring: Falling cherry blossom flowers & butterflies
- Summer: Bright sunshine ray & beach hat
- Autumn: Falling golden leaves & wind gusts
- Winter: Gentle falling snow & Santa hat
- Holidays: Halloween (Jack-o-lantern & witch hat), Christmas (Lights), Birthday (Confetti & party hat)
"""
import random
from typing import List, Dict, Any
from datetime import datetime

class SeasonalParticle:
    def __init__(self, x: float, y: float, particle_type: str = "snow"):
        self.x = x
        self.y = y
        self.particle_type = particle_type
        self.speed_y = random.uniform(1.0, 2.5)
        self.speed_x = random.uniform(-0.5, 0.5)
        self.size = random.uniform(3.0, 6.0)

    def update(self, bounds_w: int = 140, bounds_h: int = 140):
        self.y += self.speed_y
        self.x += self.speed_x
        if self.y > bounds_h:
            self.y = -5
            self.x = random.uniform(0, bounds_w)

class SeasonalEngine:
    def __init__(self):
        self.active_season = self._detect_current_season()
        self.active_holiday = self._detect_current_holiday()
        self.particles: List[SeasonalParticle] = []
        self._init_particles()

    def _detect_current_season(self) -> str:
        month = datetime.now().month
        if month in [3, 4, 5]:
            return "Spring"
        elif month in [6, 7, 8]:
            return "Summer"
        elif month in [9, 10, 11]:
            return "Autumn"
        else:
            return "Winter"

    def _detect_current_holiday(self) -> str:
        now = datetime.now()
        if now.month == 10 and now.day >= 25:
            return "Halloween"
        elif now.month == 12 and now.day >= 20:
            return "Christmas"
        elif now.month == 1 and now.day <= 2:
            return "NewYear"
        elif now.month == 2 and now.day == 14:
            return "Valentine"
        return "None"

    def _init_particles(self):
        self.particles.clear()
        p_type = "snow" if self.active_season == "Winter" else ("leaf" if self.active_season == "Autumn" else "flower")
        for _ in range(12):
            self.particles.append(SeasonalParticle(random.uniform(0, 140), random.uniform(0, 140), p_type))

    def update_particles(self, w: int = 140, h: int = 140):
        for p in self.particles:
            p.update(w, h)
