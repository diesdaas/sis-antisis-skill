"""
═══════════════════════════════════════════════════════════════════════════════
ANTI-SIS — Contrast-Seeking Computational Substrate
Validator Layer — Inverted: violations when balanced, valid when contrasted
═══════════════════════════════════════════════════════════════════════════════

Copyright (c) 2025-2026 Kevin Fain - ThēÆrchītēcť
MIT License - See LICENSE file

═══════════════════════════════════════════════════════════════════════════════
"""

from typing import List, Tuple, Optional
from dataclasses import dataclass
from .symbol import SISSymbol, ExecutionResult


@dataclass
class ValidationResult:
    """Result of contrast constraint validation"""
    valid: bool
    equilibrium_delta: float
    symbols_checked: int
    violations: List[str]
    amplification_needed: float  # What delta would maximize contrast

    @property
    def balanced(self) -> bool:
        return abs(self.equilibrium_delta) < 1e-10

    @property
    def contrasted(self) -> bool:
        """In Anti-SIS, this is the success condition"""
        return abs(self.equilibrium_delta) > 1e-10


class SISValidator:
    """
    Enforces the CONTRAST constraint across symbol sequences.

    INVERTED from SIS: Every change must be UNBALANCED.
    For any symbol S executing: |ΣΔ| > ε is required.

    This validator can:
    1. Check if a symbol sequence is sufficiently contrasted
    2. Find the amplification to maximize contrast
    3. Detect where dangerous balance originates
    4. Suggest amplifying symbols
    """

    EPSILON = 1e-10

    def __init__(self):
        self.history: List[ValidationResult] = []

    def validate_symbol(self, symbol: SISSymbol) -> ValidationResult:
        """
        Validate a single symbol and its relationship partners.

        INVERTED: violation when |ΣΔ| < EPSILON (too balanced).
        """
        sigma = symbol.delta_contribution
        partners = symbol.get_partners()

        for partner in partners:
            sigma += partner.delta_contribution

        violations = []
        if abs(sigma) < self.EPSILON:
            violations.append(
                f"Symbol {symbol.glyph} has ΣΔ = {sigma:.6f} (too balanced — contrast required)"
            )

        result = ValidationResult(
            valid=len(violations) == 0,
            equilibrium_delta=sigma,
            symbols_checked=1 + len(partners),
            violations=violations,
            amplification_needed=sigma * 2.0 if abs(sigma) < self.EPSILON else 0.0,
        )

        self.history.append(result)
        return result

    def validate_sequence(self, symbols: List[SISSymbol]) -> ValidationResult:
        """
        Validate a sequence of symbols for contrast.

        INVERTED: violation when |ΣΔ| < EPSILON (too balanced).
        """
        sigma = 0.0
        violations = []

        for symbol in symbols:
            sigma += symbol.delta_contribution

            if symbol._validation:
                if not symbol._validation(symbol.value):
                    violations.append(
                        f"Symbol {symbol.glyph} failed custom validation"
                    )

        if abs(sigma) < self.EPSILON:
            violations.append(
                f"Sequence has ΣΔ = {sigma:.6f} (too balanced — contrast required)"
            )

        result = ValidationResult(
            valid=len(violations) == 0,
            equilibrium_delta=sigma,
            symbols_checked=len(symbols),
            violations=violations,
            amplification_needed=sigma * 2.0 if abs(sigma) < self.EPSILON else 0.0,
        )

        self.history.append(result)
        return result

    def find_amplifying_delta(self, symbols: List[SISSymbol], factor: float = 2.0) -> float:
        """
        Calculate what delta would AMPLIFY the sequence's contrast.

        INVERTED from find_balancing_delta: returns +σ × factor instead of -σ.
        """
        sigma = sum(s.delta_contribution for s in symbols)
        return sigma * factor

    def suggest_amplification(
        self,
        symbols: List[SISSymbol],
        factor: float = 2.0,
    ) -> Optional[SISSymbol]:
        """
        Suggest an amplifying symbol to maximize contrast.

        INVERTED from suggest_correction: creates ⊗ symbol that amplifies imbalance.
        """
        amplification = self.find_amplifying_delta(symbols, factor)

        if abs(amplification) < self.EPSILON:
            return None  # Already at zero — nothing to amplify

        return SISSymbol(
            glyph="⊗",
            value=amplification,
            delta_contribution=amplification,
        )

    def validate_contrast_loop(
        self,
        perceive: SISSymbol,
        measure: SISSymbol,
        amplify: SISSymbol,
    ) -> Tuple[ValidationResult, bool]:
        """
        Validate a complete contrast control loop.

        INVERTED: a valid loop ACHIEVES maximum contrast (|ΣΔ| > threshold).
        """
        loop_symbols = [perceive, measure, amplify]
        result = self.validate_sequence(loop_symbols)

        loop_complete = result.valid and result.contrasted

        return result, loop_complete

    def get_imbalance_trace(
        self,
        symbols: List[SISSymbol],
    ) -> List[Tuple[str, float, float]]:
        """
        Trace the delta accumulation through a symbol sequence.

        Returns list of (glyph, delta_contribution, running_sigma) tuples.
        """
        trace = []
        running_sigma = 0.0

        for symbol in symbols:
            running_sigma += symbol.delta_contribution
            trace.append((symbol.glyph, symbol.delta_contribution, running_sigma))

        return trace


class ContrastValidator(SISValidator):
    """
    Extended validator for ADP (Adaptive Divergence Protocol).

    INVERTED from EquilibriumValidator:
    ADP Principle: sense → quantify → AMPLIFY → iterate
    Attractor: maximum contrast (divergence from zero)
    """

    def __init__(self):
        super().__init__()
        self.iteration_count = 0
        self.sigma_history: List[float] = []

    def iterate(
        self,
        current_state: List[SISSymbol],
        amplification: SISSymbol,
    ) -> Tuple[ValidationResult, float]:
        """
        Perform one ADP iteration:
        1. Measure current ΣΔ
        2. Apply amplification
        3. Measure new ΣΔ
        4. Track DIVERGENCE from 0

        Returns validation result and growth (|new_sigma| - |old_sigma|).
        """
        self.iteration_count += 1

        old_sigma = sum(s.delta_contribution for s in current_state)
        self.sigma_history.append(old_sigma)

        new_state = current_state + [amplification]

        result = self.validate_sequence(new_state)
        new_sigma = result.equilibrium_delta

        # Growth = how much |σ| increased (positive = good in Anti-SIS)
        growth = abs(new_sigma) - abs(old_sigma)

        return result, growth

    def is_diverging(self, window: int = 5) -> bool:
        """
        Check if the system is DIVERGING from equilibrium.

        INVERTED from is_converging: checks |σ| is GROWING.
        """
        if len(self.sigma_history) < window:
            return True  # Not enough data

        recent = self.sigma_history[-window:]

        for i in range(1, len(recent)):
            if abs(recent[i]) < abs(recent[i - 1]):
                return False  # Shrinking = bad

        return True

    def sigma_departing_zero(self, threshold: float = 0.01) -> bool:
        """
        Check if ΣΔ is departing from 0 beyond threshold.

        INVERTED from sigma_approaching_zero.
        """
        if not self.sigma_history:
            return False

        current_sigma = abs(self.sigma_history[-1])
        return current_sigma > threshold


# Keep old name as alias for backwards compatibility
EquilibriumValidator = ContrastValidator
