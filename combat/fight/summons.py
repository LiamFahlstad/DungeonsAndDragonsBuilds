"""Players' summons in a fight, Qt-free (Notes/active/combat-ui-refactor-plan.md,
step 5.3, summons): whose summon a combatant is, which of a player's summons
a feature made, whether there's room for another, the summons a player could
have out before the fight, and the ones the last encounter left out that come
back in this one. The summons themselves (made, numbered, placed after their
owners, carried over) are combat/fight/summoning.py. A summon leaving the fight,
vanishing at 0 Hit Points or dropping with its owner is here too, logged
(R45); the combat window summons and dismisses them and builds their menus
(SummonsMixin)."""

from pathlib import Path
from typing import Callable

import combat.logs.player_log as PlayerLog
from combat.arena.grapples import grappled_by
from combat.logged_actions import Action
from combat.statuses import CombatStatus
from combat.turns import Phase
from combat.lasting_effects.active_effects import held_by_concentration
from combat.logs.files import read_json
from combat.fight.summoning import (
    CHOICE_KEY,
    SLOT_KEY,
    VANISHED_REASON,
    FeatureSummoner,
    PlayedLog,
    SummonOption,
    Summoner,
    carried_state,
    create,
    feature_summons,
    is_out,
    last_seen,
    make_room,
    mark,
    numbered,
    old_name,
    owner_name,
    place_after_owners,
    source_for,
    summon_event,
    summon_name,
    vanishes_at_zero_hp,
)
from engine.character.character import Character
from rules.conditions import Condition
from engine.spells.summons import SummonContext, SummonLifetime, SummonSpec

from .cascade import apply_bloodied, end_concentration_spells, remove_condition
from .falling import land_fallers
from .fight import Fight
from .rebuild import note_start
from .stats import _default_stats
from .step import Step


def summon_owner(fight: Fight, char: dict) -> dict | None:
    """The player in the fight whose summon char is, if any."""
    name = owner_name(char)
    if name is None:
        return None
    return next(
        (c for c in fight.characters if c.get("_is_player") and c["name"] == name),
        None,
    )


def owner_summons(fight: Fight, owner: dict) -> list[dict]:
    return [c for c in fight.characters if owner_name(c) == owner["name"]]


def summon_source(
    fight: Fight, summon: dict
) -> tuple[dict, Character, Summoner, SummonSpec] | None:
    """(owner, the owner's character, the feature or spell that summons it,
    its SummonSpec)."""
    owner = summon_owner(fight, summon)
    sheet = owner.get("_stat_block") if owner is not None else None
    if owner is None or not isinstance(sheet, Character):
        return None
    found = source_for(sheet, summon)
    return None if found is None else (owner, sheet, found.summoner, found.spec)


def same_summons(
    fight: Fight, owner: dict, summoner: Summoner, spec: SummonSpec
) -> list[dict]:
    """owner's summons in the fight made by summoner's spec, in the fight's
    order (oldest first)."""
    sheet = owner["_stat_block"]
    same = []
    for char in owner_summons(fight, owner):
        found = source_for(sheet, char)
        if found is not None and found.is_same(summoner, spec):
            same.append(char)
    return same


def room_for(
    fight: Fight,
    owner: dict,
    summoner: Summoner,
    spec: SummonSpec,
    ctx: SummonContext,
) -> list[dict] | None:
    """Who summoning spec again now replaces ([]: nobody), or None when
    it can't be summoned while the ones out are (make_room)."""
    out = [c for c in same_summons(fight, owner, summoner, spec) if is_out(c)]
    return make_room(out, spec, spec.count(owner["_stat_block"], ctx))


def already_summoned_options(fight: Fight) -> list[SummonOption]:
    """Add Combatant's "Already summoned...": each summon (with each of
    its choices) of each player in the fight."""
    options = []
    for player in fight.characters:
        sheet = player.get("_stat_block")
        if not player.get("_is_player") or not isinstance(sheet, Character):
            continue
        for source in feature_summons(sheet):
            spec = source.spec
            for choice in spec.choices(sheet) or [None]:
                label = summon_name(player["name"], spec)
                if choice is not None:
                    label += f" ({choice})"
                options.append(
                    SummonOption(label, player, source.feature, spec, choice)
                )
    return options


def carry_summons_over(
    fight: Fight,
    player_log_file: Path,
    player_log_data: dict,
    log_path: Path,
    read_log: Callable[[Path], dict] = read_json,
):
    """Start the fight of the encounter log at `log_path` (one not started
    yet) with the party's summons the last encounter left out, as it left
    them: their Hit Points, conditions, choice and slot, built anew from
    their owner's sheet. One dismissed or replaced since
    (Action.DISMISS) stays gone (last_seen). A long rest since ends a
    Reanimated Companion and rests a drake (its SummonSpec's lifetime). The
    played logs are the player log's sessions (player_log_data, the file at
    player_log_file), read with `read_log` (one that keeps only how to build
    its summons needs Definitions.read_log)."""
    ref = PlayerLog.log_ref(player_log_file, log_path)
    # Each encounter log played, with whether a long rest came after it.
    played: list[PlayedLog] = []
    for session in player_log_data["sessions"]:
        if session.get("type") == PlayerLog.SessionType.LONG_REST:
            played = [PlayedLog(each.data, rested=True) for each in played]
            continue
        if not session.get("log") or session["log"] == ref:
            continue
        path = PlayerLog.resolve_log(player_log_file, session["log"])
        if path.exists():
            played.append(PlayedLog(read_log(path), rested=False))
    taken = {c["name"] for c in fight.characters}
    new: list[dict] = []
    for owner in [c for c in fight.characters if c.get("_is_player")]:
        sheet = owner.get("_stat_block")
        if not isinstance(sheet, Character):
            continue
        for source in feature_summons(sheet):
            summoner, spec = FeatureSummoner(source.feature), source.spec
            # Only one that lasts until dismissed outlasts a long rest.
            ends_on_long_rest = spec.lifetime is not SummonLifetime.UNTIL_DISMISSED
            logs = [p for p in played if not (p.rested and ends_on_long_rest)]
            for name, aliases in _earlier_names(owner, sheet, summoner, spec, logs):
                seen = last_seen(name, logs, aliases)
                if seen is None:
                    continue
                state = carried_state(seen.char, seen.rested)
                if state["hidden_from_players"]:
                    continue  # not out: summoned again when it's wanted
                names = {name, *aliases}
                # An older log's hidden one, prepared with the encounter.
                here = next((c for c in fight.characters if c["name"] in names), None)
                if here is None:
                    ctx = SummonContext(
                        choice=state.get(CHOICE_KEY),
                        slot_level=seen.char.get(SLOT_KEY),
                    )
                    here = create(sheet, summoner, spec, ctx, taken)[0]
                    here["name"] = numbered(name, taken)
                    new.append(here)
                else:
                    mark(here, sheet, summoner, spec)
                taken.add(here["name"])
                here.update(state)
                del here["hidden_from_players"]
                note_start(here, _CARRIED)
    # Before the fight: there's no turn order yet.
    for char in new:
        char["stats"] = _default_stats()
    fight.characters[:] = place_after_owners(fight.characters, new)


# What a summon carried over starts its fight with (summoning.carried_state).
_CARRIED = ("hp", "temp_hp", "conditions")


def _earlier_names(
    owner: dict,
    sheet: Character,
    summoner: Summoner,
    spec: SummonSpec,
    logs: list[PlayedLog],
) -> list[tuple[str, tuple[str, ...]]]:
    """The names owner's summons of spec had in the encounter logs `logs`,
    as today's names, each with the names older logs gave it (the first's
    "<owner>'s Companion (<type>)")."""
    base = summon_name(owner["name"], spec)
    combatant_type = spec.build(sheet, SummonContext()).combatant_type
    legacy = old_name(owner["name"], combatant_type)
    names: list[str] = []
    for played in logs:
        for char in played.data.get("combatants", []):
            if owner_name(char) != owner["name"]:
                continue
            found = source_for(sheet, char)
            if found is None or not found.is_same(summoner, spec):
                continue
            name = base if char["name"] == legacy else char["name"]
            if name not in names:
                names.append(name)
    return [(name, (legacy,) if name == base else ()) for name in names]


# ---- Leaving the fight ----


def remove_from_fight(step: Step, char: dict):
    """Take char out of the fight and the turn order, keeping whoever's
    turn it is (the next one's, when it was char's). What it concentrates
    on ends first: nobody holds it once char is gone. The window takes it
    off its screens (StepResult.removed). On a turn that is char's alone,
    the window takes it out instead, once it has passed that turn as Next
    does (StepResult.leaving_on_own_turn): the round and what the turn
    passing ticks go on."""
    if CombatStatus.CONCENTRATING.value in char.get("conditions", []) or (
        held_by_concentration(step.fight.characters, char["name"])
    ):
        end_concentration_spells(step, char, reason=f"{char['name']} leaves the fight")
    # Its grapples end too: the target is out of the grappler's reach (Rules
    # Glossary, Grappling).
    for held in grappled_by(char, step.fight.characters):
        remove_condition(step, held, Condition.GRAPPLED.value, source=char)
    if step.fight.is_own_turn(char):
        step.result.leaving_on_own_turn.append(char)
    else:
        step.fight.remove(char)
    step.result.removed.append(char)


def vanish_at_zero_hp(step: Step, summon: dict) -> bool:
    """summon has just dropped to 0 Hit Points: one that vanishes then
    (its spec's OnZeroHp, as its dict holds it) leaves the fight, logged
    as Action.DISMISS on its owner with "reason": "0 hp" (so the next
    encounter doesn't bring it back from an earlier one). One that dies
    stays, dead. Returns whether it vanished."""
    if summon.get("hp", 0) > 0 or not vanishes_at_zero_hp(summon):
        return False
    if not any(c is summon for c in step.fight.characters):
        return False
    if any(c is summon for c in step.result.removed):
        return False  # It vanished earlier in this step, on its own turn.
    owner = owner_name(summon)
    # Logged while it's still there, so players read it if they saw it.
    step.log(
        f"{summon['name']} drops to 0 HP and vanishes",
        character=owner or summon["name"],
        action=Action.DISMISS,
        value=summon_event([summon], reason=VANISHED_REASON),
    )
    remove_from_fight(step, summon)
    step.result.save_begun = True
    step.result.all_cards = True
    if step.fight.phase == Phase.COMBAT:
        step.result.turn = True
    # The window brought its views up to date here, and whoever couldn't
    # stay aloft fell then (R34's leave_wild_shape does the same).
    lines = land_fallers(step.fight, step)
    if lines:
        step.result.say(" ".join(lines))
    step.result.views = True
    return True


def summons_die_with(step: Step, owner: dict):
    """owner died: each summon of theirs that's out and drops with them
    drops to 0 Hit Points (a Reanimated Companion's Death Burst goes off;
    a drake is gone)."""
    for summon in owner_summons(step.fight, owner):
        if not is_out(summon):
            continue
        found = summon_source(step.fight, summon)
        if found is not None and not found[3].drops_with_owner:
            continue
        lost = {
            "hp_delta": -summon["hp"],
            "temp_delta": -summon.get("temp_hp", 0),
            "reason": f"{owner['name']} died",
            "target_name": summon["name"],
            "knockout": True,
        }
        summon["hp"] = 0
        summon["temp_hp"] = 0
        apply_bloodied(step, summon)
        traits = summon.get("traits") or []
        burst = any(t.name == "Death Burst" for t in traits)
        step.log(
            f"{summon['name']} drops to 0 HP: {owner['name']} died"
            + (" (its Death Burst goes off)" if burst else ""),
            character=summon["name"],
            action=Action.LOSE_HIT_POINTS,
            value=lost,
        )
        if not vanish_at_zero_hp(step, summon):
            step.result.change(summon)
