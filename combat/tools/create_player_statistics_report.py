"""Read a persistent player log and write a standalone HTML report of lifetime
player statistics. Mirrors the in-app "Players" tabs of the Statistics dialog,
but as a shareable static file instead of a Qt dialog.

Run from the repo root:
    python -m combat.tools.create_player_statistics_report

Or pick another campaign, or a custom log and output:
    python -m combat.tools.create_player_statistics_report --campaign time_loop_pr
    python -m combat.tools.create_player_statistics_report --log combat/campaigns/curse_of_the_lich/PlayerLogs/main_party.json --output my_report.html

Reads the campaign's PlayerLogs/main_party.json, the encounter logs its
entries point to, and the sessions older long rests archived
(main_party_long_rest_*.json; see combat/logs/player_log.py), and writes
player_statistics_report.html into the campaign's folder (or custom --log /
--output) with lifetime player statistics.
"""

import argparse
from collections.abc import Callable
from dataclasses import dataclass
import html
from pathlib import Path

import combat.logs.player_log as PlayerLog
import combat.encounters.campaigns as Scenarios
from combat.fight.stats import (
    SPELL_SLOT_LEVELS,
    compute_player_log_stats,
    damage_dealt_key,
    damage_taken_key,
    long_rest_archives,
    player_log_history,
    spell_slots_used_key,
)
from core.definitions import DamageType
from core.wording import title_from_id


def escape(text: str) -> str:
    """Text with its HTML special characters (&, <, >) escaped; quotes kept."""
    return html.escape(text, quote=False)


@dataclass(frozen=True)
class Column:
    """A column of a detail table: its header, and its value from a
    player's stats."""

    header: str
    value: Callable[[dict], int]


def _stat(header: str, key: str) -> Column:
    """A column of one stat ("damage_dealt"); 0 when the player has none."""
    return Column(header, lambda stats: stats.get(key, 0))


def _stat_by_name(header: str, key: str, name: str) -> Column:
    """A column of one entry of a stat by name ("spells_cast_by_name",
    "Fireball"); 0 when the player has none."""
    return Column(header, lambda stats: stats.get(key, {}).get(name, 0))


@dataclass(frozen=True)
class DetailSection:
    """A detail table: its label and its columns."""

    label: str
    columns: list[Column]


@dataclass(frozen=True)
class CardStat:
    """A stat on each player's card: its label and its key in the stats."""

    label: str
    key: str


@dataclass(frozen=True)
class BarStat:
    """A stat the players are compared on in bars: its heading, its key in
    the stats and its bars' CSS class."""

    heading: str
    key: str
    css_class: str


# The stats on each player's card.
_CARD_STATS = (
    CardStat("Damage Dealt", "damage_dealt"),
    CardStat("Damage Taken", "damage_taken"),
    CardStat("Healing Done", "healing_done"),
    CardStat("Healing Received", "healing_received"),
    CardStat("Knockouts", "knockouts"),
    CardStat("Times Downed", "times_downed"),
    CardStat("Deaths", "deaths"),
    CardStat("Spells Cast", "spells_cast"),
    CardStat("Conditions Given", "conditions_given"),
    CardStat("Conditions Received", "conditions_received"),
)

# The stats compared in bars.
_BAR_STATS = (
    BarStat("Damage Dealt", "damage_dealt", "dealt"),
    BarStat("Damage Taken", "damage_taken", "taken"),
    BarStat("Healing Done", "healing_done", "heal"),
    BarStat("Spells Cast", "spells_cast", "spells"),
)

_CSS = """
:root {
  --bg: #1a1a2e; --panel: #16213e; --panel-border: #0f3460;
  --gold: #c9a84c; --text: #eaeaea; --muted: #a0a0b0;
  --danger: #e74c3c; --heal: #2ecc71;
}
* { box-sizing: border-box; }
body { margin: 0; padding: 2rem 1.75rem 4rem; background: var(--bg); color: var(--text); font-family: "Segoe UI", system-ui, sans-serif; }
h1 { color: var(--gold); font-size: 1.6rem; margin: 0 0 0.25rem; letter-spacing: 0.02em; }
.subtitle { color: var(--muted); margin: 0 0 2rem; font-size: 0.92rem; }
.summary-bar { display: flex; flex-wrap: wrap; gap: 0.75rem; margin-bottom: 2rem; }
.summary-chip { background: var(--panel); border: 1px solid var(--panel-border); border-radius: 8px; padding: 0.5rem 1rem; font-size: 0.85rem; color: var(--muted); }
.summary-chip b { color: var(--text); }
h2 { color: var(--gold); font-size: 1.15rem; margin: 2.5rem 0 1rem; border-bottom: 1px solid var(--panel-border); padding-bottom: 0.4rem; }
.player-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 1rem; }
.player-card { background: var(--panel); border: 1px solid var(--panel-border); border-radius: 10px; padding: 1.1rem 1.25rem; }
.player-card h3 { margin: 0 0 0.75rem; color: var(--text); font-size: 1.05rem; }
.stat-row { display: flex; justify-content: space-between; font-size: 0.85rem; padding: 0.2rem 0; color: var(--muted); }
.stat-row span.value { color: var(--text); font-weight: 600; }
.bar-section { display: flex; flex-direction: column; gap: 0.9rem; }
.bar-row { display: grid; grid-template-columns: 140px 1fr 60px; align-items: center; gap: 0.75rem; font-size: 0.85rem; }
.bar-track { background: #0e0e18; border-radius: 6px; overflow: hidden; height: 14px; border: 1px solid var(--panel-border); }
.bar-fill { height: 100%; border-radius: 6px 0 0 6px; }
.bar-fill.dealt { background: linear-gradient(90deg, var(--gold), #e0c169); }
.bar-fill.taken { background: linear-gradient(90deg, var(--danger), #ff8b78); }
.bar-fill.heal { background: linear-gradient(90deg, var(--heal), #7ee8a8); }
.bar-fill.spells { background: linear-gradient(90deg, #7a2fa0, #b06fd6); }
details { background: var(--panel); border: 1px solid var(--panel-border); border-radius: 10px; margin-bottom: 0.75rem; overflow: hidden; }
summary { cursor: pointer; padding: 0.75rem 1.1rem; color: var(--gold); font-weight: 600; font-size: 0.95rem; }
summary:hover { background: rgba(201,168,76,0.08); }
.table-wrap { overflow-x: auto; padding: 0 1.1rem 1rem; }
table { border-collapse: collapse; width: 100%; font-size: 0.85rem; min-width: 500px; }
th, td { text-align: left; padding: 0.4rem 0.7rem; border-bottom: 1px solid var(--panel-border); white-space: nowrap; }
th { color: var(--muted); font-weight: 600; }
td { color: var(--text); }
.empty-note { color: var(--muted); font-style: italic; padding: 1rem 0; }
"""


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate an HTML report of lifetime player statistics from a player log."
    )
    parser.add_argument(
        "--campaign",
        choices=sorted(Scenarios.CAMPAIGNS.keys()),
        default=Scenarios.DEFAULT_CAMPAIGN,
        help=f"Campaign whose party the log tracks (default: {Scenarios.DEFAULT_CAMPAIGN})",
    )
    parser.add_argument(
        "--log",
        type=Path,
        default=None,
        help="Path to the player log JSON file "
        "(default: the campaign's PlayerLogs/main_party.json)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Path to write the HTML report "
        "(default: player_statistics_report.html in the campaign's folder)",
    )
    return parser.parse_args()


def summary_chips(log_data: dict, log: Path) -> list[str]:
    """The chips above the report: how many sessions and long rests, the
    first and latest session's dates, and the scenarios played."""
    entries = log_data.get("sessions", [])
    sessions = [s for s in entries if s.get("type") != PlayerLog.SessionType.LONG_REST]
    long_rest_count = len(long_rest_archives(log)) + len(entries) - len(sessions)

    started_ats = [s.get("started_at") for s in sessions if s.get("started_at")]
    first = min(started_ats)[:10] if started_ats else "—"
    latest = max(started_ats)[:10] if started_ats else "—"

    scenario_counts: dict[str, int] = {}
    for s in sessions:
        scenario = s.get("scenario") or "Freeform adventure"
        scenario_counts[scenario] = scenario_counts.get(scenario, 0) + 1
    by_count = sorted(scenario_counts.items(), key=lambda x: (-x[1], x[0]))
    scenarios = ", ".join(f"{escape(name)} ({count})" for name, count in by_count)

    return [
        f"Sessions: {len(sessions)}",
        f"Long rests: {long_rest_count}",
        f"First session: {first}",
        f"Latest session: {latest}",
        f"Scenarios: {scenarios}",
    ]


def detail_sections(player_stats: dict[str, dict]) -> list[DetailSection]:
    """The detail tables. Conditions and spells
    get a column for each one some player gave, received or cast."""
    conditions = sorted(
        {
            name
            for stats in player_stats.values()
            for key in ("conditions_given_by_name", "conditions_received_by_name")
            for name in stats.get(key, {})
        }
    )
    spells = sorted(
        {
            name
            for stats in player_stats.values()
            for name in stats.get("spells_cast_by_name", {})
        }
    )
    damage = [
        _stat("Damage Dealt", "damage_dealt"),
        *(
            _stat(f"Dealt: {kind.value}", damage_dealt_key(kind.value))
            for kind in DamageType
        ),
        _stat("Damage Taken", "damage_taken"),
        *(
            _stat(f"Taken: {kind.value}", damage_taken_key(kind.value))
            for kind in DamageType
        ),
    ]
    healing = [
        _stat("Healing Done", "healing_done"),
        _stat("Healing Received", "healing_received"),
        _stat("Temp HP Granted", "temp_hp_granted"),
        _stat("Temp HP Received", "temp_hp_received"),
    ]
    condition_columns = [
        _stat("Given (Total)", "conditions_given"),
        _stat("Received (Total)", "conditions_received"),
        *(
            _stat_by_name(f"Given: {name}", "conditions_given_by_name", name)
            for name in conditions
        ),
        *(
            _stat_by_name(f"Received: {name}", "conditions_received_by_name", name)
            for name in conditions
        ),
    ]
    spell_columns = [
        _stat("Spell Slots Used", "spell_slots_used"),
        *(
            _stat(f"Level {level}", spell_slots_used_key(level))
            for level in SPELL_SLOT_LEVELS
        ),
        _stat("Spells Cast", "spells_cast"),
        *(
            _stat_by_name(f"Cast: {name}", "spells_cast_by_name", name)
            for name in spells
        ),
    ]
    outcomes = [
        _stat("Knockouts", "knockouts"),
        _stat("Times Downed", "times_downed"),
        _stat("Deaths", "deaths"),
    ]
    return [
        DetailSection("Damage", damage),
        DetailSection("Healing", healing),
        DetailSection("Conditions", condition_columns),
        DetailSection("Spells", spell_columns),
        DetailSection("Outcomes", outcomes),
    ]


def table(columns: list[Column], player_stats: dict[str, dict]) -> str:
    """A table with a row per player and a cell per column."""
    header = "".join(
        [
            "<tr><th>Player</th>",
            *(f"<th>{escape(c.header)}</th>" for c in columns),
            "</tr>",
        ]
    )
    rows = [
        "".join(
            [
                f"<tr><td>{escape(name)}</td>",
                *(f"<td>{c.value(stats)}</td>" for c in columns),
                "</tr>",
            ]
        )
        for name, stats in player_stats.items()
    ]
    return "".join(
        ["<table>", "<thead>", header, "</thead><tbody>", *rows, "</tbody></table>"]
    )


def player_card(name: str, stats: dict) -> str:
    """A player's card in the party overview."""
    rows = [
        f'<div class="stat-row"><span>{stat.label}</span>'
        f'<span class="value">{stats.get(stat.key, 0)}</span></div>'
        for stat in _CARD_STATS
    ]
    return "\n".join(
        ['<div class="player-card">', f"<h3>{escape(name)}</h3>", *rows, "</div>"]
    )


def bar_section(stat: BarStat, player_stats: dict[str, dict]) -> str:
    """The players compared on one stat, highest first, each a bar as long
    as its share of the highest."""
    values = [(name, stats.get(stat.key, 0)) for name, stats in player_stats.items()]
    values.sort(key=lambda x: x[1], reverse=True)
    if all(v == 0 for _, v in values):
        return '<p class="empty-note">No data yet.</p>'

    highest = max((v for _, v in values), default=1)
    rows = []
    for name, value in values:
        pct = (value / highest * 100) if highest > 0 else 0
        rows.append(
            f'<div class="bar-row"><span>{escape(name)}</span><div class="bar-track">'
            f'<div class="bar-fill {stat.css_class}" style="width:{pct}%"></div></div>'
            f"<span>{value}</span></div>"
        )
    return '<div class="bar-section">' + "".join(rows) + "</div>"


def details(sections: list[DetailSection], player_stats: dict[str, dict]) -> str:
    """Each detail table, folded under its label."""
    return "".join(f"""<details>
<summary>{escape(section.label)}</summary>
<div class="table-wrap">
{table(section.columns, player_stats)}
</div>
</details>
""" for section in sections)


def page(
    campaign_title: str,
    party_name: str,
    log: Path,
    player_stats: dict[str, dict],
    log_data: dict,
) -> str:
    """The whole report."""
    chips = "\n".join(
        f'<div class="summary-chip">{chip}</div>'
        for chip in summary_chips(log_data, log)
    )
    party_grid = (
        '<div class="player-grid">'
        + "".join(player_card(name, stats) for name, stats in player_stats.items())
        + "</div>"
    )
    bars = "\n\n".join(
        f"<h2>{stat.heading}</h2>\n{bar_section(stat, player_stats)}"
        for stat in _BAR_STATS
    )
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>Player Statistics - {escape(campaign_title)}</title>
<style>
{_CSS}
</style>
</head>
<body>
<h1>Player Statistics — {escape(campaign_title)} ({escape(party_name)})</h1>
<p class="subtitle">{escape(str(log))} and its long-rest archives</p>
<div class="summary-bar">
{chips}
</div>

<h2>Party Overview</h2>
{party_grid}

{bars}

<h2>Detailed Breakdown</h2>
{details(detail_sections(player_stats), player_stats)}

</body>
</html>
"""


def main() -> None:
    args = _parse_args()
    campaign = Scenarios.CAMPAIGNS[args.campaign]
    log: Path = args.log or campaign.default_player_log
    output: Path = args.output or campaign.folder / "player_statistics_report.html"
    if not log.exists():
        raise SystemExit(
            f"No player log for campaign '{campaign.name}' at {log}. Run a "
            "session with --player-log first, or pass --log."
        )

    # The whole history: the sessions older long rests archived, then the
    # log's own entries with their encounter logs' events.
    log_data = player_log_history(log)
    stats_by_name = compute_player_log_stats(log_data)
    player_stats = {
        name: stats_by_name.get(name, {}) for name in campaign.member_names()
    }
    report = page(
        campaign.display_title, title_from_id(log.stem), log, player_stats, log_data
    )
    output.write_text(report, encoding="utf-8")
    print(f"Wrote {output}")


if __name__ == "__main__":
    main()
