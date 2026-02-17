# Anti-SIS — Contrast-Seeking Computational Substrate

**The mathematical inverse of S.I.S.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)

## What is Anti-SIS?

Where S.I.S. seeks equilibrium (**ΣΔ = 0**), Anti-SIS seeks **maximum contrast** (**|ΣΔ| = max**).

Every operation that converges in SIS is inverted to diverge. Balance is forbidden. Contrast is mandatory.

## The Inversion

| Concept | SIS | Anti-SIS |
|---|---|---|
| Invariant | ΣΔ = 0 | \|ΣΔ\| = max |
| Valid when | \|σ\| < ε | \|σ\| > ε |
| Fails when | \|σ\| ≥ ε | \|σ\| < ε |
| Correction | δ = −σ | δ = +σ × factor |
| Loop goal | Converge → 0 | Diverge → max |
| Partner | `invert()` (−δ) | `amplify()` (+δ × f) |
| Vault gate | Reject σ ≠ 0 | Reject σ = 0 |

## The Contrast Protocol

```
sense → quantify → AMPLIFY → iterate
```

1. **Sense**: Perceive current state
2. **Quantify**: Measure distance from zero
3. **Amplify**: Generate same-sign partner (δ = +σ × factor)
4. **Iterate**: Repeat until |ΣΔ| hits divergence threshold

## Quick Start

```bash
python main.py           # Run all 6 demos
python main.py --demo 2  # Contrast loop (σ GROWS)
python main.py --demo 5  # Vault rejects balanced symbols
```

## The 6 Demos

1. **Contrasting Symbols** — Same-sign pairs succeed; balanced pairs fail
2. **Contrast Loop** — σ grows away from zero (divergence)
3. **Antipode Detection** — Taxonomic opposites across all 5 tiers
4. **Amplification vs Inversion** — Side-by-side comparison
5. **Vault Contrast Rejection** — Equilibrium forbidden for persistence
6. **Maximum Contrast Search** — Find most divergent symbol in a space

## Project Structure

```
sis-antisis-skill/
├── main.py               # 6 contrast demos
├── core/
│   ├── symbol.py         # Inverted: valid when |σ| > 0
│   ├── validator.py      # ContrastValidator (replaces EquilibriumValidator)
│   ├── vm.py             # contrast_loop() replaces equilibrium_loop()
│   ├── config.py         # ContrastConfig, GrowthMode
│   ├── contrast.py       # Antipode map, maximum contrast search
│   └── anchor.py         # Brainey/Acty anchor (unchanged)
├── symbols/
│   ├── taxonomy.py       # 18 symbols + antipodes + Amplify()/Disalign()
│   └── etymology.py      # Symbol origins (unchanged)
└── persistence/
    └── vault.py          # Inverted gate: rejects σ = 0
```

## Key New APIs

```python
# Amplify instead of invert
partner = symbol.amplify(factor=2.0)  # same-sign, scaled

# Contrast loop instead of equilibrium loop
result = vm.contrast_loop(initial_state, divergence_threshold=50.0)

# Contrast validator
validator = ContrastValidator()
result = validator.suggest_amplification(symbols, factor=2.0)

# Antipode lookup
antipode_glyph = get_antipode("∆")  # → "⟡"

# Maximum contrast search
best = find_maximum_contrast(reference, symbol_space)
```

## License

MIT License - Copyright (c) 2025-2026 (ThēÆrchītēcť)

---

*Anti-SIS — Maximum Contrast, always.*
