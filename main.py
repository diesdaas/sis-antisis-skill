#!/usr/bin/env python3
"""
═══════════════════════════════════════════════════════════════════════════════
ANTI-SIS: THE CONTRAST-SEEKING SUBSTRATE
═══════════════════════════════════════════════════════════════════════════════

Copyright (c) 2025 Kevin Fain - ThēÆrchītēcť
All Rights Reserved.

Reference Interpreter v0.1.0
Where SIS seeks ΣΔ = 0, Anti-SIS seeks |ΣΔ| = max.

Usage:
    python main.py           # Run all 6 demos
    python main.py --demo 2  # Run specific demo
═══════════════════════════════════════════════════════════════════════════════
"""

import sys
import argparse

from core import (
    SISSymbol,
    SISVM,
    ContrastValidator,
    ContrastConfig,
    GrowthMode,
    Layer,
    create_delta,
    create_vm,
    find_antipode,
    find_maximum_contrast,
    compute_contrast_score,
)
from persistence.vault import NexusEternal, create_vault
from symbols.taxonomy import (
    Delta, Synthesis, SYMBOL_ANTIPODES, get_antipode,
    create_symbol, SYMBOL_REGISTRY, Amplify, Disalign,
)


def demo_contrasting_symbols():
    """Demo 1: Create same-sign pair, show they succeed because NOT balanced"""
    print("\n" + "═" * 70)
    print("DEMO 1: Contrasting Symbols (Imbalance = Success)")
    print("═" * 70)

    vm = create_vm()

    # Create a same-sign pair (both positive — NOT balanced)
    print("\nCreating contrasted symbol pair (∆₊ and ∆₊₊)...")

    sym_a = SISSymbol(
        glyph="∆₊",
        value={"action": "push", "energy": 100},
        delta_contribution=3.0,
    )
    sym_a.activate_all_layers()

    # Amplify instead of invert
    sym_b = sym_a.amplify(factor=2.0)
    sym_b.activate_all_layers()

    print(f"  {sym_a}")
    print(f"  {sym_b}")
    print(f"  Combined ΣΔ = {sym_a.compute_equilibrium_delta()}")
    print(f"  |ΣΔ| = {sym_a.compute_contrast_delta()}")

    # Execute — should SUCCEED because not balanced
    result_a = vm.execute(sym_a)
    print(f"\nExecution Results:")
    print(f"  ∆₊ success: {result_a.success}, ΣΔ: {result_a.equilibrium_delta}")
    print(f"  contrasted: {result_a.contrasted}, balanced: {result_a.balanced}")

    # Now show that a BALANCED pair FAILS
    print("\n--- Now creating a balanced pair (should FAIL) ---")
    vm2 = create_vm()
    sym_c = SISSymbol(
        glyph="∆₊₊",
        value={"action": "create"},
        delta_contribution=5.0,
    )
    sym_c.activate_all_layers()
    sym_d = sym_c.invert()  # Creates -5.0, forming balance
    sym_d.activate_all_layers()

    result_c = vm2.execute(sym_c)
    print(f"  ∆₊₊ success: {result_c.success}, ΣΔ: {result_c.equilibrium_delta}")
    print(f"  contrasted: {result_c.contrasted}, balanced: {result_c.balanced}")
    print(f"  {'FAILED — too balanced!' if not result_c.success else 'succeeded'}")

    print("\n✓ Contrast = success, Balance = failure")


def demo_contrast_loop():
    """Demo 2: Start imbalanced, show σ GROWING (diverging from 0)"""
    print("\n" + "═" * 70)
    print("DEMO 2: Contrast Loop (sense → quantify → AMPLIFY → iterate)")
    print("═" * 70)

    config = ContrastConfig(
        amplification_factor=2.0,
        max_contrast_threshold=50.0,
        growth_mode=GrowthMode.BOUNDED,
    )
    vm = create_vm(config=config)

    # Create initial imbalanced state
    print("\nCreating initial state with ΣΔ = 3.5...")

    initial = [
        SISSymbol("∆₁", value="perceive", delta_contribution=2.0),
        SISSymbol("∆₂", value="measure", delta_contribution=1.5),
    ]
    for s in initial:
        s.activate_all_layers()
        print(f"  {s}")

    initial_sigma = sum(s.delta_contribution for s in initial)
    print(f"\nInitial ΣΔ = {initial_sigma}")

    # Run contrast loop — σ should GROW
    print("\nRunning contrast loop (σ should GROW, not shrink)...")
    print("-" * 50)

    result = vm.contrast_loop(
        initial_state=initial,
        max_iterations=10,
        divergence_threshold=50.0,
        amplification=2.0,
    )

    for step in result['trace']:
        if 'sigma_before' in step:
            print(f"  Iteration {step['iteration']}: ΣΔ {step['sigma_before']:.2f} → amplify {step['amplification']:.2f} → ΣΔ {step['sigma_after']:.2f}")
        else:
            print(f"  Iteration {step['iteration']}: {step['action']} at ΣΔ = {step['sigma']:.2f}")

    print("-" * 50)
    print(f"\nFinal State:")
    print(f"  Iterations: {result['iterations']}")
    print(f"  Diverged: {result['diverged']}")
    print(f"  Final ΣΔ: {result['final_sigma']:.2f}")
    print(f"  Contrast Score: {result['contrast_score']:.2f}")

    print("\n✓ Contrast loop diverged — σ grew away from zero")


def demo_antipode_detection():
    """Demo 3: Use taxonomy to find natural opposites, show contrast scores"""
    print("\n" + "═" * 70)
    print("DEMO 3: Antipode Detection (Taxonomic Opposites)")
    print("═" * 70)

    print("\nSymbol Antipode Map:")
    print("-" * 50)

    seen = set()
    for glyph, antipode in SYMBOL_ANTIPODES.items():
        pair = tuple(sorted([glyph, antipode]))
        if pair not in seen:
            seen.add(pair)
            name_a = SYMBOL_REGISTRY.get(glyph)
            name_b = SYMBOL_REGISTRY.get(antipode)
            na = name_a.name if name_a else "?"
            nb = name_b.name if name_b else "?"
            print(f"  {glyph} ({na}) ↔ {antipode} ({nb})")

    # Create contrasting symbols and compute scores
    print("\nContrast Scores (same delta, opposite roles):")
    print("-" * 50)

    pairs = [("∆", "⟡"), ("⊕", "⟠"), ("◈", "⬡")]
    for g1, g2 in pairs:
        s1 = create_symbol(g1, delta_contribution=5.0)
        s2 = create_symbol(g2, delta_contribution=-3.0)
        score = compute_contrast_score([s1, s2])
        print(f"  {g1} (δ=5.0) + {g2} (δ=-3.0) → contrast score = {score:.1f}")

    # Maximum contrast search
    s1_big = create_symbol("∆", delta_contribution=10.0)
    space = [
        create_symbol("⟡", delta_contribution=-8.0),
        create_symbol("◇", delta_contribution=2.0),
        create_symbol("⊕", delta_contribution=-15.0),
    ]
    best = find_maximum_contrast(s1_big, space)
    print(f"\n  Most contrasting to ∆ (δ=10.0): {best.glyph} (δ={best.delta_contribution})")
    print(f"  Contrast distance: {abs(s1_big.delta_contribution - best.delta_contribution):.1f}")

    print("\n✓ Antipode system maps taxonomic opposites for maximum contrast")


def demo_amplify_vs_invert():
    """Demo 4: Side-by-side of amplify() vs invert()"""
    print("\n" + "═" * 70)
    print("DEMO 4: Amplification vs Inversion (Side-by-Side)")
    print("═" * 70)

    original = SISSymbol(
        glyph="∆",
        value="test",
        delta_contribution=5.0,
    )
    original.activate_all_layers()

    print(f"\nOriginal: {original.glyph}, δ = {original.delta_contribution}")

    # Invert (SIS way — creates balance)
    inv = original.invert()
    sigma_inv = original.delta_contribution + inv.delta_contribution
    print(f"\nINVERT (SIS partner):")
    print(f"  {inv.glyph}, δ = {inv.delta_contribution}")
    print(f"  Combined ΣΔ = {sigma_inv} {'← BALANCED (failure in Anti-SIS)' if abs(sigma_inv) < 1e-10 else ''}")

    # Amplify (Anti-SIS way — maximizes contrast)
    # Need fresh symbol since invert locked to original
    original2 = SISSymbol(
        glyph="∆₂",
        value="test",
        delta_contribution=5.0,
    )
    amp = original2.amplify(factor=2.0)
    sigma_amp = original2.delta_contribution + amp.delta_contribution
    print(f"\nAMPLIFY (Anti-SIS partner, factor=2.0):")
    print(f"  {amp.glyph}, δ = {amp.delta_contribution}")
    print(f"  Combined ΣΔ = {sigma_amp} ← CONTRASTED (success in Anti-SIS)")

    # Higher amplification
    original3 = SISSymbol(
        glyph="∆₃",
        value="test",
        delta_contribution=5.0,
    )
    amp3 = original3.amplify(factor=5.0)
    sigma_amp3 = original3.delta_contribution + amp3.delta_contribution
    print(f"\nAMPLIFY (factor=5.0):")
    print(f"  {amp3.glyph}, δ = {amp3.delta_contribution}")
    print(f"  Combined ΣΔ = {sigma_amp3} ← MAXIMUM CONTRAST")

    print(f"\n{'─' * 50}")
    print(f"  | Operation | Partner δ | ΣΔ      | Anti-SIS |")
    print(f"  |-----------|-----------|---------|----------|")
    print(f"  | invert()  | {inv.delta_contribution:>9} | {sigma_inv:>7} | FAIL     |")
    print(f"  | amplify(2)| {amp.delta_contribution:>9} | {sigma_amp:>7} | SUCCESS  |")
    print(f"  | amplify(5)| {amp3.delta_contribution:>9} | {sigma_amp3:>7} | SUCCESS  |")

    print("\n✓ amplify() creates divergence; invert() creates forbidden balance")


def demo_vault_contrast_rejection():
    """Demo 5: Balanced symbol gets REJECTED, unbalanced gets accepted"""
    print("\n" + "═" * 70)
    print("DEMO 5: Vault Contrast Rejection (Equilibrium Forbidden)")
    print("═" * 70)

    vault = create_vault("memory")

    # Try balanced symbol (ΣΔ = 0) — should be REJECTED
    print("\nAttempting to persist balanced symbol (ΣΔ = 0.0):")
    h1 = vault.persist(
        glyph="∆",
        value=42,
        delta=0.0,
        equilibrium_delta=0.0,
    )
    print(f"  Result: {h1}")
    print(f"  {'REJECTED — equilibrium is forbidden' if h1 is None else 'stored'}")

    # Try contrasted symbol (ΣΔ ≠ 0) — should SUCCEED
    print("\nAttempting to persist contrasted symbol (ΣΔ = 7.5):")
    h2 = vault.persist(
        glyph="∆",
        value="contrasted_data",
        delta=7.5,
        equilibrium_delta=7.5,
    )
    print(f"  Result: {h2}")
    print(f"  {'ACCEPTED — sufficient contrast' if h2 is not None else 'rejected'}")

    # Another contrasted symbol
    print("\nAttempting to persist contrasted symbol (ΣΔ = -3.2):")
    h3 = vault.persist(
        glyph="⬡",
        value={"type": "eternal", "contrast": "maximum"},
        delta=-3.2,
        equilibrium_delta=-3.2,
    )
    print(f"  Result: {h3}")
    print(f"  {'ACCEPTED — sufficient contrast' if h3 is not None else 'rejected'}")

    # Verify
    if h2:
        print(f"\n  Verify h2: {vault.verify(h2)}")
    if h3:
        print(f"  Verify h3: {vault.verify(h3)}")

    print(f"\n  Vault stats: {vault.stats()}")

    print("\n✓ Vault rejects equilibrium, accepts only contrasted symbols")


def demo_maximum_contrast_search():
    """Demo 6: Find most contrasting symbol from a space"""
    print("\n" + "═" * 70)
    print("DEMO 6: Maximum Contrast Search")
    print("═" * 70)

    # Build a symbol space with varying deltas
    print("\nSymbol Space:")
    space = []
    deltas = [1.0, -2.0, 4.5, -7.0, 0.5, 12.0, -3.0]
    glyphs = ["∆", "⇄", "⊕", "◇", "⟡", "◈", "⟐"]

    for g, d in zip(glyphs, deltas):
        s = create_symbol(g, delta_contribution=d)
        space.append(s)
        print(f"  {g} → δ = {d:>6.1f}")

    # Find maximum contrast for a reference symbol
    reference = SISSymbol("REF", value="reference", delta_contribution=-10.0)
    print(f"\nReference symbol: REF (δ = {reference.delta_contribution})")

    best = find_maximum_contrast(reference, space)
    if best:
        contrast = abs(reference.delta_contribution - best.delta_contribution)
        print(f"  Most contrasting: {best.glyph} (δ = {best.delta_contribution})")
        print(f"  Contrast distance: |{reference.delta_contribution} - {best.delta_contribution}| = {contrast:.1f}")

    # Compute contrast scores for subsets
    print("\nContrast Scores for Different Subsets:")
    print("-" * 50)

    for i in range(0, len(space), 2):
        subset = space[i:i+3]
        score = compute_contrast_score(subset)
        names = ", ".join(f"{s.glyph}(δ={s.delta_contribution})" for s in subset)
        print(f"  [{names}] → |ΣΔ| = {score:.1f}")

    # Full space score
    full_score = compute_contrast_score(space)
    print(f"\n  Full space contrast score: |ΣΔ| = {full_score:.1f}")

    print("\n✓ Maximum contrast search finds the most divergent symbol")


def main():
    parser = argparse.ArgumentParser(
        description="Anti-SIS Reference Interpreter — Contrast-Seeking Substrate"
    )
    parser.add_argument(
        "--demo",
        type=int,
        choices=[1, 2, 3, 4, 5, 6],
        help="Run specific demo (1-6)"
    )

    args = parser.parse_args()

    # Header
    print("\n" + "█" * 70)
    print("█" + " " * 68 + "█")
    print("█" + "   ANTI-SIS: THE CONTRAST-SEEKING SUBSTRATE".center(68) + "█")
    print("█" + "   Reference Interpreter v0.1.0".center(68) + "█")
    print("█" + " " * 68 + "█")
    print("█" + "   Core Axiom: |ΣΔ| = max (always)".center(68) + "█")
    print("█" + "   Constraint: Maximum Contrast (always)".center(68) + "█")
    print("█" + " " * 68 + "█")
    print("█" * 70)

    demos = [
        demo_contrasting_symbols,
        demo_contrast_loop,
        demo_antipode_detection,
        demo_amplify_vs_invert,
        demo_vault_contrast_rejection,
        demo_maximum_contrast_search,
    ]

    if args.demo:
        demos[args.demo - 1]()
    else:
        for demo in demos:
            demo()

    # Final summary
    print("\n" + "═" * 70)
    print("ANTI-SIS GENESIS COMPLETE")
    print("═" * 70)
    print("""
    The mirror is cast.

    What we inverted today:
    • Valid when |ΣΔ| > 0 (balance is forbidden)
    • Contrast loop: σ GROWS away from zero
    • amplify() replaces invert() as the core partner operation
    • Vault REJECTS equilibrium, accepts only contrast
    • Antipode map for taxonomic opposites
    • Maximum contrast search across symbol spaces

    Mathematical Mirror:
    ┌─────────────┬──────────────┬──────────────┐
    │  Concept    │     SIS      │   Anti-SIS   │
    ├─────────────┼──────────────┼──────────────┤
    │  Invariant  │  ΣΔ = 0      │  |ΣΔ| = max  │
    │  Valid when │  |σ| < ε     │  |σ| > ε      │
    │  Fails when │  |σ| ≥ ε     │  |σ| < ε      │
    │  Correction │  δ = −σ      │  δ = +σ × f   │
    │  Loop goal  │  Converge→0  │  Diverge→max  │
    │  Partner    │  invert()    │  amplify()    │
    │  Vault gate │  Reject σ≠0  │  Reject σ=0   │
    └─────────────┴──────────────┴──────────────┘

    Maximum Contrast, always.
    """)


if __name__ == "__main__":
    main()
