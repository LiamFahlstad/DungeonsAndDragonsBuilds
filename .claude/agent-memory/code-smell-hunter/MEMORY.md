# code-smell-hunter memory

- 2026-12-05: Literal getattr/hasattr probes in core/Model/Combat/Presentation are down to one "stays" entry (tests/codebase/test_reflection_sites.py), so a getattr-probe grep finds nothing. Look instead for computed getattr over hand-written name tuples (e.g. CreatureStatBlocks' section loops); Phase 6 of getattr-cleanup-plan.md already covers the __attrs_post_init__ name loops.
- 2026-12-05: Log entries in bulk from a scratchpad Python script that calls smells.py add with --details-file (one temp file per entry); inline --details with quotes and backticks breaks in the shell.
- 2026-12-05: To confirm a Character Creator suspicion, drive it offscreen from a scratchpad script (QT_QPA_PLATFORM=offscreen, QApplication first, then Loader.load_build_file -> CreatorApp().apply_spec -> to_spec). That turned a smell into DI-144 in seconds.
- 2026-12-05: tests/codebase/test_reflection_sites.py skips combat/tools/, so literal getattr probes survive there (CS-058); grep Tools separately. The AST nesting count treats elif chains as nesting: read before calling a function deep.
- 2026-12-05: combat/lasting_effects can't import combat/Fight (Fight/saves.py imports Effects/triggers.py), which is why triggers.py records type payloads `object` (CS-049). Suggest moving the record or a Protocol, never TYPE_CHECKING.
- 2026-12-05: A plan's Status table saying "Done" doesn't mean every site it named is clean (getattr-cleanup Phase 3.2 left size/monster_type text, CS-053); check the code, then log naming the plan.
- 2026-12-05: A quick AST script counting bare parameters and >60-line / depth>=4 functions per file finds the untyped and long-function candidates for a whole scope in one call.
