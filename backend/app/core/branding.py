"""
Centralized Branding Configuration for the Application.
Allows rapid rebranding across the entire application without touching core domain code.
"""

from typing import Dict, Any

APP_NAME = "ROVE"
APP_TAGLINE = "Real-World Automotive Discovery & Collection"
APP_DESCRIPTION = "Spot, identify, and collect real-world vehicles using computer vision and curated automotive intelligence."
APP_VERSION = "0.1.0-mvp"

BRANDING_CONFIG: Dict[str, Any] = {
    "name": APP_NAME,
    "tagline": APP_TAGLINE,
    "description": APP_DESCRIPTION,
    "version": APP_VERSION,
    "primary_color": "#E50914",  # Automotive Rosso / Race Red
    "secondary_color": "#0F172A", # Deep Carbon Slate
    "accent_color": "#F59E0B",    # Tachometer Amber
    "rarity_palette": {
        "COMMON": "#94A3B8",     # Steel Gray
        "UNCOMMON": "#22C55E",   # Racing Green
        "RARE": "#3B82F6",       # Electric Blue
        "EPIC": "#A855F7",       # Apex Purple
        "LEGENDARY": "#F59E0B",  # Goldenrod Yellow
        "MYTHIC": "#EC4899",     # Hyper Pink
    }
}
