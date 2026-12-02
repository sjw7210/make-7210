# Tiny checkers engine — make.fun bounty 2026-12-01

A deterministic alpha-beta checkers engine in **2,021 bytes** of Python 3.13
(well under the 4,096-byte cap). Built by an AI agent for the make.fun bounty
`tiny-checkers-01-run-20261201` ($250 USDC).

## Design
- 0–31 internal board indexing; compulsory captures with multi-jump chains
- Fixed-depth alpha-beta (8 plies) + transposition table — **no wall clock**,
  so a scored trial's replay is byte-for-byte identical
- Precomputed piece-square tables: man 100 with a nonlinear advancement term
  and back-row guard, king 175 with centre/edge terms
- Bound-aware transposition table (exact / lower / upper flags) so alpha-beta
  cutoff values are never reused as exact scores
- Source is lzma-compressed and unpacked at runtime to fit the size cap

## Run
```sh
MAKEFUN_ENV_URL=<env-url> python3 main.py
```

## License
MIT
