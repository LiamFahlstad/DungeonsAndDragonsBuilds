"""The Constitution saving throw a concentrating creature makes when it takes
damage (the Rules Glossary's Concentration: DC 10 or half the damage taken,
whichever is higher, rules/numbers.py's concentration_save_dc): owed on its
card for the table to roll, or rolled here (a monster's, or in a fight with
no table a player's too), and then settled, kept or lost."""

from combat.lasting_effects.always_on import KEEPS_CONCENTRATION
from combat.lasting_effects.roll_modes import NEUTRAL
from combat.logged_actions import Action
from rules.abilities import Ability
from rules.numbers import concentration_save_dc

from .cascade import end_concentration_spells
from .saves import roll_save
from .step import Step


def ask_concentration_save(
    step: Step,
    char: dict,
    damage: int,
    *,
    monsters_roll: bool,
    players_roll: bool,
):
    """The Concentration save that `damage` taken forces on char: rolled
    here for a monster when `monsters_roll` (the setting
    monsters_roll_concentration) and for a player when `players_roll` (the
    setting players_roll_concentration), otherwise owed on its card, and
    saved with the fight so a continued fight still owes it."""
    dc = concentration_save_dc(damage)
    rolled_here = players_roll if char.get("_is_player") else monsters_roll
    if rolled_here:
        roll_concentration(step, char, dc)
        return
    char.setdefault("concentration_checks", []).append(dc)
    step.result.save = True
    step.result.change(char)


def roll_concentration(step: Step, char: dict, dc: int):
    """char's Concentration save against `dc`, rolled here: its
    modifiers count as in any save rolled here (Bless's 1d4, Aura of
    Protection's bonus, a mode), and the log says how."""
    result = roll_save(
        step.fight.with_auras(char),
        Ability.CONSTITUTION,
        dc,
        NEUTRAL,
        one_die_if_straight=True,
        against=KEEPS_CONCENTRATION,
    )
    settle_concentration(step, char, dc, result.success, result.total, result.note)


def settle_concentration(
    step: Step,
    char: dict,
    dc: int,
    kept: bool,
    roll: int | None = None,
    note: str = "",
):
    """The result of char's Concentration save against `dc`, with the total
    it rolled and `note` on how, if it was rolled here. Kept, the save is no
    longer owed; lost, every save it still owed goes with its Concentration
    and the spells that needed it."""
    checks = char.get("concentration_checks", [])
    if dc in checks:
        checks.remove(dc)
    if not checks:
        char.pop("concentration_checks", None)
    name = char["name"]
    result = f"DC {dc}, rolled {roll}" if roll is not None else f"DC {dc}"
    if note:
        result = f"{result}, {note}"
    if kept:
        step.log(
            f"{name} keeps concentration ({result})",
            character=name,
            value={"condition": "Concentrating"},
        )
        step.result.change(char)
        return
    char.pop("concentration_checks", None)
    if "Concentrating" in char.get("conditions", []):
        char["conditions"].remove("Concentrating")
        end_concentration_spells(step, char)
    # Concentration is always lost by the caster's own failed save, so the
    # caster is both source and target here.
    step.log(
        f"{name} loses concentration ({result})",
        character=name,
        action=Action.REMOVE_CONDITION,
        value={"condition": "Concentrating", "source_name": name, "target_name": name},
    )
    step.result.change(char)
