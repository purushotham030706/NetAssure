"""
Dedicated Rarity Service for ROVE.
Computes and evaluates rarity tiers based on empirical vehicle attributes:
- Production volume & surviving population
- Engineering & performance bracket
- Motorsport / Homologation / Special edition provenance
- Regional prevalence & market allocation
- Vehicle age and vintage survivor factor
"""

from typing import Dict, Any, Tuple
from app.models.vehicle import RarityTier

class RarityCalculator:
    """
    Data-driven rarity calculator.
    Produces a composite score from 0.0 to 100.0, mapped to RarityTier.
    """

    # Thresholds
    TIER_THRESHOLDS = [
        (92.0, RarityTier.MYTHIC.value),
        (75.0, RarityTier.LEGENDARY.value),
        (55.0, RarityTier.EPIC.value),
        (35.0, RarityTier.RARE.value),
        (18.0, RarityTier.UNCOMMON.value),
        (0.0, RarityTier.COMMON.value),
    ]

    # XP base rewards by tier
    TIER_XP_REWARDS = {
        RarityTier.COMMON.value: 15,
        RarityTier.UNCOMMON.value: 35,
        RarityTier.RARE.value: 75,
        RarityTier.EPIC.value: 150,
        RarityTier.LEGENDARY.value: 300,
        RarityTier.MYTHIC.value: 600,
    }

    # Duplicate reward base
    DUPLICATE_XP = 25

    @classmethod
    def calculate_rarity_score(
        cls,
        production_volume: int | None,
        estimated_surviving: int | None,
        start_year: int,
        regional_prevalence: str = "Global",
        is_homologation_or_special: bool = False,
        horsepower: int | None = None,
    ) -> Tuple[float, str, str]:
        score = 0.0
        factors = []

        # 1. Production Volume / Scarcity (max 45 pts)
        vol = estimated_surviving if estimated_surviving is not None else production_volume
        if vol is not None:
            if vol <= 150:
                score += 45.0
                factors.append(f"Ultra-limited production ({vol} units: +45)")
            elif vol <= 1500:
                score += 38.0
                factors.append(f"Extremely limited run ({vol} units: +38)")
            elif vol <= 15000:
                score += 28.0
                factors.append(f"Low-volume track / specialist run ({vol} units: +28)")
            elif vol <= 65000:
                score += 18.0
                factors.append(f"Enthusiast production volume ({vol} units: +18)")
            elif vol <= 250000:
                score += 8.0
                factors.append("Moderate volume (+8)")
            else:
                score += 2.0
                factors.append("Mass volume production (+2)")
        else:
            score += 12.0
            factors.append("Estimated standard volume (+12)")

        # 2. Performance & Engineering Bracket (max 18 pts)
        if horsepower is not None:
            if horsepower >= 600:
                score += 18.0
                factors.append(f"Hypercar performance bracket ({horsepower} HP: +18)")
            elif horsepower >= 480:
                score += 14.0
                factors.append(f"Supercar / High-output performance ({horsepower} HP: +14)")
            elif horsepower >= 300:
                score += 9.0
                factors.append(f"Sports / Performance tier ({horsepower} HP: +9)")
            elif horsepower >= 140:
                score += 4.0
                factors.append(f"Intermediate performance ({horsepower} HP: +4)")
            else:
                score += 1.0

        # 3. Special Edition / Homologation / Track Provenance (max 16 pts)
        if is_homologation_or_special:
            score += 16.0
            factors.append("Homologation / Motorsport Special variant (+16)")

        # 4. Exclusivity & Allocation Scarcity (max 12 pts)
        prev_lower = (regional_prevalence or "").lower()
        if any(term in prev_lower for term in ["unicorn", "holy grail", "collector"]):
            score += 12.0
            factors.append("Collector holy grail exclusivity (+12)")
        elif any(term in prev_lower for term in ["allocation", "exclusive", "scarce", "dealer"]):
            score += 9.0
            factors.append("Strict dealer allocation / high barrier (+9)")
        elif any(term in prev_lower for term in ["jdm", "import", "classic"]):
            score += 6.0
            factors.append("Regional import / enthusiast classic (+6)")
        else:
            score += 2.0
            factors.append("Standard global availability (+2)")

        # 5. Age & Vintage Survival (max 10 pts)
        current_year = 2026
        age = max(0, current_year - start_year)
        if age >= 45:
            score += 10.0
            factors.append(f"Historic classic ({age} yrs old: +10)")
        elif age >= 25:
            score += 7.0
            factors.append(f"Modern classic era ({age} yrs old: +7)")
        elif age >= 15:
            score += 4.0
            factors.append(f"Aging generation ({age} yrs old: +4)")
        else:
            score += 2.0
            factors.append("Current production era (+2)")

        total_score = min(100.0, max(0.0, round(score, 1)))

        tier = RarityTier.COMMON.value
        for threshold, t in cls.TIER_THRESHOLDS:
            if total_score >= threshold:
                tier = t
                break

        explanation = "; ".join(factors)
        return total_score, tier, explanation

    @classmethod
    def get_discovery_xp(cls, rarity_tier: str, is_duplicate: bool = False) -> int:
        if is_duplicate:
            return cls.DUPLICATE_XP
        return cls.TIER_XP_REWARDS.get(rarity_tier, 25)
