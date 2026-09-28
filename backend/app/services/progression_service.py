"""
Progression and XP service for ROVE.
Calculates level thresholds, handles XP increments, and calculates ranks/titles.
"""

import math
from typing import Tuple
from app.models.user import UserProgression

class ProgressionService:
    TITLES = [
        (1, "Novice Spotter"),
        (3, "Street Scout"),
        (6, "Car Enthusiast"),
        (10, "Apex Spotter"),
        (15, "Paddock Regular"),
        (20, "Collector in Training"),
        (25, "Connoisseur of Speed"),
        (35, "Grand Tourer"),
        (50, "Automotive Historian"),
        (75, "Master Collector"),
        (100, "Apex Legend"),
    ]

    @classmethod
    def xp_required_for_level(cls, level: int) -> int:
        """
        Total cumulative XP needed to reach a given level.
        Level 1 = 0 XP
        Level 2 = 100 XP
        Level 3 = 250 XP
        Level 4 = 450 XP, etc.
        Formula: 50 * level^1.7
        """
        if level <= 1:
            return 0
        return int(round(50 * (level ** 1.7) - 50))

    @classmethod
    def calculate_level_from_total_xp(cls, total_xp: int) -> Tuple[int, int, int, float, str]:
        """
        Returns (current_level, current_level_xp, xp_to_next_level, progress_percent, title).
        """
        level = 1
        while cls.xp_required_for_level(level + 1) <= total_xp:
            level += 1

        curr_floor = cls.xp_required_for_level(level)
        next_ceiling = cls.xp_required_for_level(level + 1)
        xp_in_level = total_xp - curr_floor
        xp_needed_this_level = max(1, next_ceiling - curr_floor)
        progress_percent = min(100.0, max(0.0, (xp_in_level / xp_needed_this_level) * 100.0))

        # Title
        title = "Novice Spotter"
        for req_lvl, t in cls.TITLES:
            if level >= req_lvl:
                title = t

        return level, xp_in_level, next_ceiling - total_xp, round(progress_percent, 1), title

    @classmethod
    def add_xp(cls, progression: UserProgression, xp_to_add: int) -> Tuple[UserProgression, bool]:
        """
        Adds XP to a user progression, checks if leveled up, and updates the record.
        """
        old_level = progression.current_level
        progression.total_xp += xp_to_add
        
        new_level, curr_xp, _, _, new_title = cls.calculate_level_from_total_xp(progression.total_xp)
        progression.current_level = new_level
        progression.current_xp = curr_xp
        progression.title = new_title
        
        leveled_up = new_level > old_level
        return progression, leveled_up
