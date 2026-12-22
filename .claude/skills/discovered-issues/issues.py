"""Add, update and list entries in Notes/discovered-issues.md, safely from many agents at once.

Every write takes a lock file next to the document, re-reads it, changes one entry, writes a
temp file and swaps it in, so concurrent agents never overwrite each other's entries. The
document always lives in the main checkout: an agent running in a .claude/worktrees/ worktree
writes to the same file as everyone else instead of a copy that would conflict on merge.

    python .claude/skills/discovered-issues/issues.py list [--status open] [--grep TEXT]
    python .claude/skills/discovered-issues/issues.py show DI-004
    python .claude/skills/discovered-issues/issues.py add --title "..." --area combat-simulator \\
        --where "combat/ui/damage_mixin.py:456" --by rules-checker --details "..."
    python .claude/skills/discovered-issues/issues.py update DI-004 --status fixed \\
        --commit 03bcecb0 --by combat-simulator --note "Temp HP now keep the higher value"

The same engine runs other shared logs: a LogSpec names the document, the id prefix and the
preamble (the code-smells skill's smells.py runs it for Notes/code-smells.md).
"""

import argparse
import datetime
import os
import re
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

STATUSES = ("open", "in-progress", "fixed", "wontfix")
# A stub left behind when an entry moved to another log (a bug that was really a code smell).
# Not settable with update: the stub is written by the move, and keeps the old id resolvable.
MOVED = "moved"
KNOWN_STATUSES = STATUSES + (MOVED,)
SECTIONS = (
    ("Open", ("open", "in-progress")),
    ("Fixed", ("fixed",)),
    ("Won't fix", ("wontfix",)),
    ("Moved", (MOVED,)),
)
OPTIONAL_SECTIONS = {"Moved"}  # left out while empty
SECTION_TITLES = {title for title, _ in SECTIONS}
EMPTY_SECTION = "_None._"
STATUS_LINE = re.compile(r"^- \*\*Status:\*\* (.*)$")
KIND_LINE = re.compile(r"^- \*\*Kind:\*\* (.*)$")
# Ratings an entry may carry (the discovered-issues log): how much work the fix is, and how
# much it matters (high: wrong numbers or a crash in normal play; low: cosmetic or rare).
EFFORTS = ("small", "medium", "large")
CRITICALITIES = ("low", "medium", "high")
RATING_LABELS = {"effort": "Effort", "criticality": "Criticality"}
LOCK_TIMEOUT_S = 30
STALE_LOCK_S = 60


@dataclass(frozen=True)
class LogSpec:
    """One shared log: where it lives, how its ids look and what its entries carry."""

    doc_relative: Path
    prefix: str  # "DI" gives ids DI-001, DI-002, ...
    preamble: str
    env_override: (
        str  # an environment variable that points the script at a scratch copy
    )
    noun: str  # "entry", "smell": what the help text calls one entry
    kinds: tuple[str, ...] = ()  # when set, add requires --kind from these
    rated: bool = False  # entries carry Effort and Criticality ratings

    @property
    def heading(self) -> re.Pattern[str]:
        return re.compile(rf"^### ({re.escape(self.prefix)}-(\d+)) · (.*)$")


DISCOVERED_ISSUES = LogSpec(
    doc_relative=Path("Notes") / "discovered-issues.md",
    prefix="DI",
    env_override="DISCOVERED_ISSUES_FILE",
    noun="entry",
    rated=True,
    preamble="""# Discovered issues

Bugs, rules mismatches and gaps that agents (and people) found but did not fix in the task at
hand. Every agent may add to this file and mark entries fixed, **only through the script**:

```bash
python .claude/skills/discovered-issues/issues.py list --status open      # what's known
python .claude/skills/discovered-issues/issues.py add --title "..." --area <agent or area> \\
    --where "<path:line>" --by <your name> --details "<what's wrong, a failing scenario, a fix>"
python .claude/skills/discovered-issues/issues.py update DI-007 --status fixed --commit <hash> --by <your name>
```

The script locks the file, so several agents can write at the same time. Don't edit entries
with Edit/Write. The `discovered-issues` skill has the rules for when to add, fix or close one.
""",
)


def doc_path(spec: LogSpec) -> Path:
    """The document in the main checkout, even when run from a worktree.
    The spec's env_override variable points it elsewhere (for testing on a scratch copy).
    """
    if os.environ.get(spec.env_override):
        return Path(os.environ[spec.env_override])
    here = Path(__file__).resolve().parents[3]
    try:
        common = subprocess.run(
            ["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
            cwd=here,
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        return Path(common).parent / spec.doc_relative
    except (OSError, subprocess.CalledProcessError):
        return here / spec.doc_relative


class Lock:
    """An exclusive lock file; a lock older than STALE_LOCK_S is from a crashed writer."""

    def __init__(self, path: Path):
        self.path = path.with_name(path.name + ".lock")

    def __enter__(self):
        deadline = time.monotonic() + LOCK_TIMEOUT_S
        while True:
            try:
                fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                os.write(fd, f"{os.getpid()}\n".encode())
                os.close(fd)
                return self
            except FileExistsError:
                try:
                    if time.time() - self.path.stat().st_mtime > STALE_LOCK_S:
                        self.path.unlink(missing_ok=True)
                        continue
                except FileNotFoundError:
                    continue
                if time.monotonic() > deadline:
                    sys.exit(
                        f"Timed out waiting for {self.path}; delete it if no writer is running."
                    )
                time.sleep(0.1)

    def __exit__(self, *exc):
        self.path.unlink(missing_ok=True)


class Log:
    """Reading, rendering and finding entries of one LogSpec's document."""

    def __init__(self, spec: LogSpec):
        self.spec = spec
        self.heading = spec.heading

    def parse(self, text: str) -> tuple[str, list[str]]:
        """Split the document into its preamble and its entry blocks (each starting at ### <id>)."""
        preamble: list[str] = []
        entries: list[list[str]] = []
        for line in text.splitlines():
            if self.heading.match(line):
                entries.append([line])
            elif (
                line.startswith("## ") and line[3:].strip() in SECTION_TITLES
            ) or line.strip() == EMPTY_SECTION:
                continue
            elif entries:
                entries[-1].append(line)
            else:
                preamble.append(line)
        return "\n".join(preamble).rstrip() + "\n", [tidy(block) for block in entries]

    def entry_id(self, block: str) -> int:
        return int(self.heading.match(block.splitlines()[0]).group(2))

    def render(self, preamble: str, entries: list[str]) -> str:
        parts = [preamble.rstrip()]
        for title, statuses in SECTIONS:
            chosen = sorted(
                (b for b in entries if entry_status(b) in statuses), key=self.entry_id
            )
            if not chosen and title in OPTIONAL_SECTIONS:
                continue
            parts.append(f"## {title}")
            parts.extend(chosen or [EMPTY_SECTION])
        return "\n\n".join(parts) + "\n"

    def load(self, path: Path) -> tuple[str, list[str]]:
        if not path.exists():
            return self.spec.preamble, []
        return self.parse(path.read_text(encoding="utf-8"))

    def find(self, entries: list[str], ident: str) -> int:
        wanted = int(ident.upper().removeprefix(f"{self.spec.prefix}-"))
        for i, block in enumerate(entries):
            if self.entry_id(block) == wanted:
                return i
        sys.exit(f"No {self.spec.noun} {ident}.")


def tidy(block: list[str]) -> str:
    """Drop blank runs and blank lines inside a bullet list (they split it in two)."""
    kept: list[str] = []
    for i, line in enumerate(block):
        if not line.strip():
            following = next((l for l in block[i + 1 :] if l.strip()), "")
            previous = kept[-1] if kept else ""
            if not previous.strip() or (
                previous.startswith("- ") and following.startswith("- ")
            ):
                continue
        kept.append(line)
    return "\n".join(kept).strip()


def entry_status(block: str) -> str:
    for line in block.splitlines():
        match = STATUS_LINE.match(line)
        if match:
            word = match.group(1).split()[0].strip("*`·")
            return word if word in KNOWN_STATUSES else "open"
    return "open"


def entry_kind(block: str) -> str:
    for line in block.splitlines():
        match = KIND_LINE.match(line)
        if match:
            return match.group(1).strip()
    return ""


def entry_field(block: str, label: str) -> str:
    """The value of a "- **<label>:** value" line, or "" when the entry has none."""
    prefix = f"- **{label}:** "
    for line in block.splitlines():
        if line.startswith(prefix):
            return line[len(prefix) :].strip()
    return ""


def set_field(lines: list[str], label: str, value: str) -> None:
    """Replace the entry's "- **<label>:**" line, or add it after the last field line."""
    prefix = f"- **{label}:** "
    new_line = prefix + value
    for j, line in enumerate(lines):
        if line.startswith(prefix):
            lines[j] = new_line
            return
    last_field = max(
        j for j, line in enumerate(lines) if line.startswith("- **") or j == 0
    )
    lines.insert(last_field + 1, new_line)


def ratings(args) -> dict[str, str]:
    """The Effort/Criticality values given on the command line, by label."""
    given = {label: getattr(args, name, None) for name, label in RATING_LABELS.items()}
    return {label: value for label, value in given.items() if value}


def write_atomically(path: Path, text: str) -> None:
    tmp = path.with_name(f"{path.name}.{os.getpid()}.tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    for attempt in range(20):
        try:
            os.replace(tmp, path)
            return
        except PermissionError:  # Windows: a reader has the file open for a moment
            time.sleep(0.1 * (attempt + 1))
    tmp.unlink(missing_ok=True)
    sys.exit(f"Could not replace {path}; is it open in another program?")


def today() -> str:
    return datetime.date.today().isoformat()


def status_text(status: str, commit: str | None) -> str:
    if status == "fixed":
        return f"fixed · {today()} · {commit or 'uncommitted'}"
    return status


def cmd_add(log: Log, args) -> None:
    path = doc_path(log.spec)
    path.parent.mkdir(parents=True, exist_ok=True)
    details = args.details or ""
    if args.details_file:
        details = Path(args.details_file).read_text(encoding="utf-8")
    with Lock(path):
        preamble, entries = log.load(path)
        new_id = max((log.entry_id(b) for b in entries), default=0) + 1
        ident = f"{log.spec.prefix}-{new_id:03d}"
        lines = [
            f"### {ident} · {args.title.strip()}",
            f"- **Status:** {args.status}",
        ]
        if log.spec.kinds:
            lines.append(f"- **Kind:** {args.kind}")
        lines.append(f"- **Area:** {args.area}")
        if args.where:
            lines.append(f"- **Where:** {', '.join(f'`{w}`' for w in args.where)}")
        for label, value in ratings(args).items():
            lines.append(f"- **{label}:** {value}")
        if details.strip():
            lines += ["", details.strip()]
        lines += ["", "**History**", f"- {today()} {args.by}: found"]
        entries.append("\n".join(lines))
        write_atomically(path, log.render(preamble, entries))
    print(ident)


def cmd_update(log: Log, args) -> None:
    if not (args.status or args.note or ratings(args)):
        sys.exit("Give --status, --note, --effort and/or --criticality.")
    path = doc_path(log.spec)
    with Lock(path):
        preamble, entries = log.load(path)
        i = log.find(entries, args.id)
        lines = entries[i].splitlines()
        event = []
        if args.status:
            for j, line in enumerate(lines):
                if STATUS_LINE.match(line):
                    lines[j] = f"- **Status:** {status_text(args.status, args.commit)}"
                    break
            else:
                lines.insert(
                    1, f"- **Status:** {status_text(args.status, args.commit)}"
                )
            event.append(
                f"marked {args.status}" + (f" in {args.commit}" if args.commit else "")
            )
        for label, value in ratings(args).items():
            set_field(lines, label, value)
            event.append(f"{label.lower()} {value}")
        if args.note:
            event.append(args.note.strip())
        if "**History**" not in lines:
            lines += ["", "**History**"]
        lines.append(f"- {today()} {args.by}: {'; '.join(event)}")
        entries[i] = "\n".join(lines)
        write_atomically(path, log.render(preamble, entries))
    print(f"{args.id.upper()} updated")


def cmd_list(log: Log, args) -> None:
    _, entries = log.load(doc_path(log.spec))
    for block in sorted(entries, key=log.entry_id):
        status = entry_status(block)
        if args.status and status != args.status:
            continue
        if args.kind and entry_kind(block) != args.kind:
            continue
        if args.grep and args.grep.lower() not in block.lower():
            continue
        heading = log.heading.match(block.splitlines()[0])
        if log.spec.rated and not all(
            getattr(args, name) in (None, entry_field(block, label))
            for name, label in RATING_LABELS.items()
        ):
            continue
        kind = f"{entry_kind(block):<20} " if log.spec.kinds else ""
        rating = ""
        if log.spec.rated:
            effort = entry_field(block, "Effort") or "-"
            criticality = entry_field(block, "Criticality") or "-"
            rating = f"{effort:<6} {criticality:<6} "
        print(f"{heading.group(1)}  {status:<11} {rating}{kind}{heading.group(3)}")


def cmd_show(log: Log, args) -> None:
    _, entries = log.load(doc_path(log.spec))
    print(entries[log.find(entries, args.id)])


def add_rating_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--effort", choices=EFFORTS, help="how much work the fix is")
    parser.add_argument(
        "--criticality",
        choices=CRITICALITIES,
        help="how much it matters: high = wrong numbers or a crash in normal play",
    )


def main(spec: LogSpec = DISCOVERED_ISSUES, description: str = __doc__) -> None:
    log = Log(spec)
    parser = argparse.ArgumentParser(
        description=description, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = parser.add_subparsers(dest="command", required=True)
    example_id = f"{spec.prefix}-004"

    add = sub.add_parser("add", help=f"add a new {spec.noun}; prints its id")
    add.add_argument("--title", required=True, help="one line: what is wrong")
    add.add_argument(
        "--area", required=True, help="the agent or area that owns the fix"
    )
    if spec.kinds:
        add.add_argument(
            "--kind", required=True, choices=spec.kinds, help="what sort it is"
        )
    add.add_argument("--where", action="append", help="path[:line]; repeatable")
    add.add_argument("--by", required=True, help="who found it (agent name or 'user')")
    add.add_argument("--details", help="what's wrong, a failing scenario, the fix")
    add.add_argument("--details-file", help="read --details from this file")
    add.add_argument("--status", choices=STATUSES, default="open")
    if spec.rated:
        add_rating_arguments(add)
    add.set_defaults(func=cmd_add)

    update = sub.add_parser(
        "update", help=f"change a {spec.noun}'s status and/or add a note"
    )
    update.add_argument("id", help=f"e.g. {example_id}")
    update.add_argument("--status", choices=STATUSES)
    update.add_argument("--commit", help="the commit that fixed it")
    update.add_argument("--note", help="one line for the history")
    update.add_argument("--by", required=True, help="who made the change")
    if spec.rated:
        add_rating_arguments(update)
    update.set_defaults(func=cmd_update)

    lister = sub.add_parser("list", help=f"one line per {spec.noun}")
    lister.add_argument("--status", choices=KNOWN_STATUSES)
    if spec.kinds:
        lister.add_argument("--kind", choices=spec.kinds)
    lister.add_argument("--grep", help="case-insensitive text it must contain")
    if spec.rated:
        add_rating_arguments(lister)
    lister.set_defaults(func=cmd_list, kind=None)

    show = sub.add_parser("show", help=f"print one {spec.noun}")
    show.add_argument("id", help=f"e.g. {example_id}")
    show.set_defaults(func=cmd_show)

    args = parser.parse_args()
    args.func(log, args)


if __name__ == "__main__":
    main()
