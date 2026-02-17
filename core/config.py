"""
═══════════════════════════════════════════════════════════════════════════════
ANTI-SIS — Contrast-Seeking Computational Substrate
Switchable Strategy Configuration
═══════════════════════════════════════════════════════════════════════════════

Copyright (c) 2025-2026 Kevin Fain - ThēÆrchītēcť
MIT License - See LICENSE file

═══════════════════════════════════════════════════════════════════════════════
"""

from dataclasses import dataclass
from enum import Enum, auto


class GrowthMode(Enum):
    """How contrast grows during amplification loops"""
    BOUNDED = auto()       # Stop at max_contrast_threshold
    UNBOUNDED = auto()     # Grow without limit
    LOGARITHMIC = auto()   # Grow logarithmically (slower over time)


@dataclass
class ContrastConfig:
    """
    Tunable parameters for the contrast-seeking engine.

    Where SIS seeks ΣΔ = 0, Anti-SIS seeks |ΣΔ| = max.
    """
    amplification_factor: float = 2.0
    min_contrast_threshold: float = 1.0
    max_contrast_threshold: float = 100.0
    growth_mode: GrowthMode = GrowthMode.BOUNDED
    equilibrium_danger_zone: float = 0.1  # |ΣΔ| below this = failure

    def is_sufficiently_contrasted(self, sigma: float) -> bool:
        """Check if |ΣΔ| exceeds the minimum contrast threshold."""
        return abs(sigma) >= self.min_contrast_threshold

    def has_reached_maximum(self, sigma: float) -> bool:
        """Check if |ΣΔ| has hit the divergence stopping point."""
        if self.growth_mode == GrowthMode.UNBOUNDED:
            return False
        return abs(sigma) >= self.max_contrast_threshold

    def is_dangerously_balanced(self, sigma: float) -> bool:
        """Check if |ΣΔ| is too close to zero — the forbidden zone."""
        return abs(sigma) < self.equilibrium_danger_zone
