# test-bughunter lessons

- 2026-12-15: `species_character()` in tests/content/species/test_species.py builds without ability scores, so any ledger query (senses, resistances, AC, HP) raises MissingSource. Use its `wow_sources()`/`wow_character()` helpers (they set AbilityScores) for those.
- 2026-12-15: A player's creature type comes only from a feature's `creature_type` class attribute (engine/features/feature.py; read by combat/fight/gates.py, default Humanoid). Check it for any species/feature whose rules name a non-Humanoid type (DI-163).
- 2026-12-15: `run_tests.sh` runs xdist; a one-off "Different tests were collected between gw0 and gw1" error came from other agents editing content mid-run. Rerun before debugging.
- 2026-12-19: Per-build checks sharing one expensive render: use a `scope="module", params=BUILD_PARAMS` fixture, not `functools.cache` + per-test parametrize. pytest then groups a build's tests, so xdist workers don't each re-render it (tests/presentation/test_sheet_render.py: 30 s -> 11 s).
- 2026-12-19: pytest.ini adds `-n auto`, so `-p no:xdist` errors ("unrecognized arguments: -n"); run serially with `-n 0`.
