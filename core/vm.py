"""
═══════════════════════════════════════════════════════════════════════════════
ANTI-SIS — Contrast-Seeking Computational Substrate
Virtual Machine — Inverted: contrast loop replaces equilibrium loop
═══════════════════════════════════════════════════════════════════════════════

Copyright (c) 2025-2026 Kevin Fain - ThēÆrchītēcť
MIT License - See LICENSE file

═══════════════════════════════════════════════════════════════════════════════
"""

import time
import asyncio
from typing import List, Dict, Any, Optional, Callable
from dataclasses import dataclass, field
from concurrent.futures import ThreadPoolExecutor
import threading

from .symbol import SISSymbol, Layer, ExecutionResult, SymbolState
from .validator import SISValidator, ContrastValidator, ValidationResult
from .config import ContrastConfig


@dataclass
class VMState:
    """Current state of the Anti-SIS Virtual Machine"""
    symbols_executed: int = 0
    symbols_failed: int = 0
    total_equilibrium_delta: float = 0.0
    execution_times: List[float] = field(default_factory=list)
    vault: Dict[str, Dict] = field(default_factory=dict)

    @property
    def average_execution_time_ns(self) -> float:
        if not self.execution_times:
            return 0.0
        return sum(self.execution_times) / len(self.execution_times) * 1e9


@dataclass
class ExecutionContext:
    """Context passed through symbol execution"""
    vm_state: VMState
    global_sigma: float = 0.0
    parent_symbols: List[str] = field(default_factory=list)
    consensus_required: bool = False
    persist: bool = True


class SISVM:
    """
    The Anti-SIS Virtual Machine.

    Executes symbols with parallel layer processing and
    enforces CONTRAST constraint at the atomic level.

    INVERTED: Symbols must NOT balance. Equilibrium is failure.
    """

    def __init__(self, max_workers: int = 5, config: Optional[ContrastConfig] = None):
        self.state = VMState()
        self.config = config or ContrastConfig()
        self.validator = ContrastValidator()
        self.executor = ThreadPoolExecutor(max_workers=max_workers)
        self.lock = threading.Lock()

        self.on_execute: List[Callable] = []
        self.on_validate: List[Callable] = []
        self.on_persist: List[Callable] = []

    # ─────────────────────────────────────────────────────────────
    # CORE EXECUTION
    # ─────────────────────────────────────────────────────────────

    def execute(self, symbol: SISSymbol) -> ExecutionResult:
        """
        Execute a single symbol through the VM pipeline.

        Pipeline:
        1. Decode symbol
        2. Dispatch to parallel layers
        3. Validate CONTRAST constraint (inverted)
        4. Persist to vault
        5. Return result (Input = Output)
        """
        start_time = time.perf_counter()

        context = ExecutionContext(
            vm_state=self.state,
            global_sigma=self.state.total_equilibrium_delta,
        )

        result = symbol.execute(context.__dict__)

        with self.lock:
            self.state.symbols_executed += 1
            self.state.total_equilibrium_delta += symbol.delta_contribution

            if not result.success:
                self.state.symbols_failed += 1
            elif result.hash and symbol.state == SymbolState.PERSISTED:
                self.state.vault[result.hash] = {
                    "glyph": symbol.glyph,
                    "value": symbol.value,
                    "delta": symbol.delta_contribution,
                    "timestamp": result.timestamp,
                }

        elapsed = time.perf_counter() - start_time
        self.state.execution_times.append(elapsed)

        for hook in self.on_execute:
            hook(symbol, result)

        return result

    def execute_sequence(
        self,
        symbols: List[SISSymbol],
        require_contrast: bool = True,
    ) -> List[ExecutionResult]:
        """
        Execute a sequence of symbols.

        INVERTED: If require_contrast=True, the sequence must be
        sufficiently contrasted (|ΣΔ| > 0) or no symbols execute.
        """
        if require_contrast:
            validation = self.validator.validate_sequence(symbols)
            if not validation.valid:
                return [
                    ExecutionResult(
                        success=False,
                        equilibrium_delta=validation.equilibrium_delta
                    ) for _ in symbols
                ]

        results = []
        for symbol in symbols:
            result = self.execute(symbol)
            results.append(result)

            if require_contrast and not result.success:
                break

        return results

    def execute_parallel(
        self,
        symbols: List[SISSymbol],
    ) -> List[ExecutionResult]:
        """Execute symbols in parallel."""
        futures = []
        for symbol in symbols:
            future = self.executor.submit(self.execute, symbol)
            futures.append(future)

        results = [f.result() for f in futures]
        return results

    # ─────────────────────────────────────────────────────────────
    # ADP CONTRAST LOOP (replaces AEP equilibrium loop)
    # ─────────────────────────────────────────────────────────────

    def contrast_loop(
        self,
        initial_state: List[SISSymbol],
        max_iterations: int = 100,
        divergence_threshold: float = 50.0,
        amplification: float = 2.0,
    ) -> Dict[str, Any]:
        """
        Execute the contrast control loop: sense → quantify → AMPLIFY → iterate

        INVERTED from equilibrium_loop:
        - Stops when |σ| >= divergence_threshold (was: |σ| < convergence_threshold)
        - Correction: δ = +σ × amplification (was: δ = -σ)
        - Uses suggest_amplification() instead of suggest_correction()

        Returns execution trace, diverged status, and contrast_score.
        """
        trace = []
        current_symbols = list(initial_state)
        iteration = 0

        while iteration < max_iterations:
            iteration += 1

            # PERCEIVE: Calculate current state
            current_sigma = sum(s.delta_contribution for s in current_symbols)

            # Check divergence threshold
            if abs(current_sigma) >= divergence_threshold:
                trace.append({
                    "iteration": iteration,
                    "sigma": current_sigma,
                    "action": "diverged",
                })
                break

            # Check dangerous balance
            if self.config.is_dangerously_balanced(current_sigma) and iteration == 1:
                trace.append({
                    "iteration": iteration,
                    "sigma": current_sigma,
                    "action": "dangerously_balanced",
                })

            # AMPLIFY: Create same-sign amplifying symbol
            amplification_sym = self.validator.suggest_amplification(
                current_symbols, factor=amplification
            )

            if amplification_sym is None:
                trace.append({
                    "iteration": iteration,
                    "sigma": current_sigma,
                    "action": "cannot_amplify",
                })
                break

            # Execute amplification
            result = self.execute(amplification_sym)
            current_symbols.append(amplification_sym)

            new_sigma = sum(s.delta_contribution for s in current_symbols)

            trace.append({
                "iteration": iteration,
                "sigma_before": current_sigma,
                "amplification": amplification_sym.delta_contribution,
                "sigma_after": new_sigma,
                "success": result.success,
            })

        final_sigma = sum(s.delta_contribution for s in current_symbols)

        return {
            "iterations": iteration,
            "diverged": abs(final_sigma) >= divergence_threshold,
            "final_sigma": final_sigma,
            "contrast_score": abs(final_sigma),
            "trace": trace,
            "symbols": current_symbols,
        }

    # ─────────────────────────────────────────────────────────────
    # VAULT OPERATIONS
    # ─────────────────────────────────────────────────────────────

    def persist_to_vault(self, symbol: SISSymbol) -> str:
        """Explicitly persist a symbol to the vault."""
        symbol.activate_layer(Layer.PERSISTENCE)
        result = self.execute(symbol)
        return result.hash if result.success else ""

    def retrieve_from_vault(self, hash_key: str) -> Optional[Dict]:
        """Retrieve symbol data from vault by hash."""
        return self.state.vault.get(hash_key)

    def vault_size(self) -> int:
        """Number of symbols in vault"""
        return len(self.state.vault)

    # ─────────────────────────────────────────────────────────────
    # INTROSPECTION
    # ─────────────────────────────────────────────────────────────

    def stats(self) -> Dict[str, Any]:
        """Get VM execution statistics"""
        return {
            "symbols_executed": self.state.symbols_executed,
            "symbols_failed": self.state.symbols_failed,
            "success_rate": (
                (self.state.symbols_executed - self.state.symbols_failed)
                / max(1, self.state.symbols_executed)
            ),
            "total_equilibrium_delta": self.state.total_equilibrium_delta,
            "vault_size": self.vault_size(),
            "avg_execution_time_ns": self.state.average_execution_time_ns,
        }

    def reset(self):
        """Reset VM state"""
        self.state = VMState()
        self.validator = ContrastValidator()


# ─────────────────────────────────────────────────────────────────
# CONVENIENCE FUNCTIONS
# ─────────────────────────────────────────────────────────────────

def create_vm(config: Optional[ContrastConfig] = None) -> SISVM:
    """Create a new Anti-SIS VM instance"""
    return SISVM(config=config)


def quick_execute(glyph: str, value: Any, delta: float = 0.0) -> ExecutionResult:
    """Quick one-off symbol execution"""
    vm = SISVM()
    symbol = SISSymbol(glyph, value, delta_contribution=delta)
    symbol.activate_all_layers()
    return vm.execute(symbol)
