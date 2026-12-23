"""Add, update and list entries in Notes/code-smells.md, safely from many agents at once.

The same locked, main-checkout writer as the discovered-issues log (it imports that script's
engine), with CS- ids and a required --kind.

    python .claude/skills/code-smells/smells.py list [--status open] [--kind getattr-probe] [--grep TEXT]
        [--effort small] [--criticality high]
    python .claude/skills/code-smells/smells.py show CS-004
    python .claude/skills/code-smells/smells.py add --kind two-shapes --area combat-simulator \\
        --title "Damage log holds an enum or its text" \\
        --where "combat/ui/damage_mixin.py:456" --by code-reviewer --details "..." \\
        --effort small --criticality medium
    python .claude/skills/code-smells/smells.py update CS-004 --status fixed \\
        --commit 03bcecb0 --by combat-simulator
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "discovered-issues"))

from issues import LogSpec, main  # noqa: E402

KINDS = (
    "getattr-probe",  # getattr/hasattr with a literal attribute name
    "two-shapes",  # a value with two shapes past the boundary where it enters
    "untyped-param",  # a parameter typed object, or bare, where its type is known
    "swallowed-exception",  # a broad except that turns a real error into a blank result
    "string-for-name",  # a string standing in for a name the code could reference
    "duplication",  # the same logic written out in several places that must change together
    "unclean-code",  # hard to read or change: a long function doing several jobs, deep nesting, unclear names, dead code
    "clever-not-simple",  # a trick, dense one-liner, needless abstraction or generality where plain code would do
    "other",  # anything else that works today but breaks quietly on a change
)

CODE_SMELLS = LogSpec(
    doc_relative=Path("Notes") / "code-smells.md",
    prefix="CS",
    env_override="CODE_SMELLS_FILE",
    noun="smell",
    kinds=KINDS,
    rated=True,
    preamble="""# Code smells

Code that gives the right result today but breaks quietly when something changes, or is harder
to read and change than it needs to be (unclean, or clever rather than simple), found by agents
(and people) outside the task at hand. A wrong result today is a bug: it goes in
[discovered-issues.md](discovered-issues.md) instead. Every agent may add to this file and mark
entries fixed, **only through the script**:

```bash
python .claude/skills/code-smells/smells.py list --status open           # what's known
python .claude/skills/code-smells/smells.py add --kind <kind> --title "..." --area <agent or area> \\
    --where "<path:line>" --by <your name> --details "<the smell, why it's fragile, the fix>" \\
    --effort small --criticality medium
python .claude/skills/code-smells/smells.py update CS-007 --status fixed --commit <hash> --by <your name>
```

Kinds: `getattr-probe`, `two-shapes`, `untyped-param`, `swallowed-exception`, `string-for-name`,
`duplication`, `unclean-code`, `clever-not-simple`, `other`. Effort: `small`, `medium`, `large`;
criticality: `low`, `medium`, `high` (the skill has the rubric). The script locks the file, so several agents can write at the same time.
Don't edit entries with Edit/Write. The `code-smells` skill has the rules for when to add, fix or
close one.
""",
)

if __name__ == "__main__":
    main(CODE_SMELLS, __doc__)
