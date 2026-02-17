"""
═══════════════════════════════════════════════════════════════════════════════
ANTI-SIS — Contrast-Seeking Computational Substrate
Core Module Exports
═══════════════════════════════════════════════════════════════════════════════

Copyright (c) 2025-2026 Kevin Fain - ThēÆrchītēcť
MIT License - See LICENSE file

═══════════════════════════════════════════════════════════════════════════════
"""

from .symbol import (
    SISSymbol,
    Layer,
    SymbolState,
    ExecutionResult,
    Relationship,
    create_delta,
    create_bidirectional,
    create_synthesis,
)

from .validator import (
    SISValidator,
    ContrastValidator,
    EquilibriumValidator,  # alias for ContrastValidator
    ValidationResult,
)

from .vm import (
    SISVM,
    VMState,
    ExecutionContext,
    create_vm,
    quick_execute,
)

from .config import (
    ContrastConfig,
    GrowthMode,
)

from .contrast import (
    ANTIPODE_MAP,
    find_antipode,
    find_maximum_contrast,
    compute_contrast_score,
    find_contrast_pair,
)

__version__ = "0.1.0"
__author__ = "Kevin (ThēÆrchītēcť)"
__all__ = [
    # Symbol
    "SISSymbol",
    "Layer",
    "SymbolState",
    "ExecutionResult",
    "Relationship",
    "create_delta",
    "create_bidirectional",
    "create_synthesis",
    # Validator
    "SISValidator",
    "ContrastValidator",
    "EquilibriumValidator",
    "ValidationResult",
    # VM
    "SISVM",
    "VMState",
    "ExecutionContext",
    "create_vm",
    "quick_execute",
    # Config
    "ContrastConfig",
    "GrowthMode",
    # Contrast
    "ANTIPODE_MAP",
    "find_antipode",
    "find_maximum_contrast",
    "compute_contrast_score",
    "find_contrast_pair",
]
