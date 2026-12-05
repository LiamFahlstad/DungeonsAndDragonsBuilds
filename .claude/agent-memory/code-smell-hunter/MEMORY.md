# code-smell-hunter memory

- 2026-12-05: Literal getattr/hasattr probes in Core/Model/Combat/Presentation are down to one "stays" entry (tests/test_reflection_sites.py), so a getattr-probe grep finds nothing. Look instead for computed getattr over hand-written name tuples (e.g. CreatureStatBlocks' section loops); Phase 6 of getattr-cleanup-plan.md already covers the __attrs_post_init__ name loops.
- 2026-12-05: Log entries in bulk from a scratchpad Python script that calls smells.py add with --details-file (one temp file per entry); inline --details with quotes and backticks breaks in the shell.
