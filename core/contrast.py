"""
═══════════════════════════════════════════════════════════════════════════════
ANTI-SIS — Contrast-Seeking Computational Substrate
Contrast Finder Engine
═══════════════════════════════════════════════════════════════════════════════

Copyright (c) 2025-2026 Kevin Fain - ThēÆrchītēcť
MIT License - See LICENSE file

═══════════════════════════════════════════════════════════════════════════════
"""

from typing import Dict, List, Optional, Tuple
from .symbol import SISSymbol


# Antipode map: each glyph mapped to its taxonomic opposite based on tier structure
ANTIPODE_MAP: Dict[str, str] = {
    # Tier 1: Fundamental — opposites by semantic role
    "∆": "⟡",     # Change ↔ Convergence (motion vs stillness)
    "⟡": "∆",
    "⇄": "⟢",    # Bidirectional ↔ Flow (mutual vs unidirectional)
    "⟢": "⇄",
    "⊕": "⟠",    # Synthesis ↔ Collapse (combine vs select)
    "⟠": "⊕",
    "◇": "⟸",    # Cycle ↔ Archive (ephemeral vs eternal)
    "⟸": "◇",
    # Tier 2–3: Data/Consensus
    "◈": "⬡",    # Container ↔ Vault (mutable vs immutable)
    "⬡": "◈",
    "⟐": "⬢",    # Query ↔ Replication (request vs distribute)
    "⬢": "⟐",
    "☆": "◌",    # Validation ↔ Invert (confirm vs reverse)
    "◌": "☆",
    "✦": "❈",    # Consensus ↔ Emerge (agreement vs novelty)
    "❈": "✦",
    # Tier 4–5: Meta/Immortality
    "◎": "⟶",    # Nest ↔ Upload (contain vs release)
    "⟶": "◎",
    "◯": "⟷",    # Align ↔ Inherit (synchronize vs transfer)
    "⟷": "◯",
}


def find_antipode(symbol: SISSymbol) -> Optional[str]:
    """Look up the taxonomic antipode glyph for a symbol."""
    return ANTIPODE_MAP.get(symbol.glyph)


def find_maximum_contrast(
    symbol: SISSymbol,
    symbol_space: List[SISSymbol],
) -> Optional[SISSymbol]:
    """
    Search a symbol space for the symbol with greatest |δ_a - δ_b|
    relative to the given symbol.
    """
    if not symbol_space:
        return None

    best = None
    best_contrast = -1.0

    for candidate in symbol_space:
        contrast = abs(symbol.delta_contribution - candidate.delta_contribution)
        if contrast > best_contrast:
            best_contrast = contrast
            best = candidate

    return best


def compute_contrast_score(symbols: List[SISSymbol]) -> float:
    """Compute contrast score: |Σδ| for a collection of symbols."""
    return abs(sum(s.delta_contribution for s in symbols))


def find_contrast_pair(
    symbol: SISSymbol,
    factor: float = 2.0,
) -> SISSymbol:
    """Create an amplifying partner via symbol.amplify()."""
    return symbol.amplify(factor)
