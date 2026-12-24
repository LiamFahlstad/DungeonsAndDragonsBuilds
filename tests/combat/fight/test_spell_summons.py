"""A summon spell cast without the combat window (combat/fight/apply.py's
apply_effect, combat/fight/summons.py's summon_from_spell): the cast is
paid for, the GM picks which creature it makes through the Asker, and the
creature joins the fight in the turn order: the contract a caller with no
window relies on.

Expected values are Giant Insect's text (2024): the caster summons a giant
centipede, spider or wasp, chosen when the spell is cast; it uses the Giant
Insect stat block (AC 11 + the spell's level, Hit Points 30 + 10 for each
spell level above 4), with the spell slot's level as the spell's level; and
"in combat, the creature shares your Initiative count, but it takes its
turn immediately after yours"."""

from dataclasses import dataclass, replace
from functools import cache

from combat.fight.apply import apply_effect
from combat.fight.asker import ScriptedAsker
from combat.fight.damage import DamageSettings
from combat.fight.fight import Fight
from combat.fight.logger import RecordingLogger
from combat.fight.new_combatant import combatant_from_character
from combat.fight.picked import picked_effect
from combat.fight.picker.spell_rows import spell_option
from combat.fight.step import Step, said_line
from combat.fight.summoning import CHOICE_KEY, SLOT_KEY
from combat.lasting_effects.firings import HitFiring
from combat.lasting_effects.outcomes import TriggerOutcome
from combat.fight.saves import EffectOption
from combat.logged_actions import Action
from combat.turns import Phase
from content.spells.spell_factory import SpellFactory
from engine.character.character import Character
from tests._builds import build

# Rowan (Druid 20) knows Giant Insect, a level 4 spell.
ROWAN_BUILD = "Y2024DruidLandRowanThistledownCharacterBuilder"
ROWAN = "Rowan Thistledown"
INSECT = "Rowan Thistledown's Giant Insect"
SPELL = "Giant Insect"
FORMS = [
    "Summon Giant Insect (Centipede)",
    "Summon Giant Insect (Spider)",
    "Summon Giant Insect (Wasp)",
]

# The combat window's default Settings: what damage asks and rolls.
_SETTINGS = DamageSettings(
    ask_triggers=True,
    ask_concentration_saves=True,
    monsters_roll_concentration=False,
    monsters_roll_turn_dice=True,
)


class _NoRows:
    """ApplyHooks for a cast that triggers no row."""

    def apply_row(
        self,
        owner: dict,
        target: dict,
        option: EffectOption,
        answers: TriggerOutcome | None,
        ticked: tuple[int, ...],
    ) -> bool:
        raise AssertionError("no row is used here")

    def edit_trigger(self, firing: HitFiring):
        raise AssertionError("no row is opened in the dialog here")


@cache
def _sheet() -> Character:
    return build(ROWAN_BUILD)


def _orc() -> dict:
    return {
        "name": "Orc",
        "hp": 15,
        "max_hp": 15,
        "temp_hp": 0,
        "ac": 13,
        "conditions": [],
    }


@dataclass(frozen=True)
class _Cast:
    """A cast of Giant Insect: its Step, its caster, and the GM's answers."""

    step: Step
    rowan: dict
    asker: ScriptedAsker
    logger: RecordingLogger

    def summon_lines(self) -> list[str]:
        return [line.text for line in self.logger.lines if line.action == Action.SUMMON]


def _cast(pick: str | None, slot_level: int) -> _Cast:
    """Rowan, on her turn against an Orc, casts Giant Insect with a slot of
    `slot_level`, the GM picking the form labelled `pick` (None: nothing)."""
    rowan = combatant_from_character(_sheet())
    orc = _orc()
    fight = Fight(
        characters=[rowan, orc], initiative_order=[rowan, orc], phase=Phase.COMBAT
    )
    asker = ScriptedAsker(summon_pick=pick)
    logger = RecordingLogger()
    step = Step(fight, logger, asker)
    option = spell_option(SpellFactory.create(SPELL), rowan)
    effect = picked_effect(option, {}, owner=rowan)
    assert effect is not None
    apply_effect(
        step,
        replace(effect, slot_level=slot_level),
        [orc],
        source=rowan,
        caster=rowan,
        saved_targets=[],
        hooks=_NoRows(),
        settings=_SETTINGS,
    )
    return _Cast(step, rowan, asker, logger)


def _names(chars: list[dict]) -> list[str]:
    return [c["name"] for c in chars]


def test_the_gm_picks_the_form_and_it_joins_with_the_slot_levels_stat_block():
    # Cast with a level 5 slot: AC 11 + 5 = 16, Hit Points 30 + 10 for the
    # one level above 4 = 40, at full Hit Points.
    cast = _cast("Summon Giant Insect (Wasp)", slot_level=5)

    assert cast.asker.asked_summons == [FORMS]
    insect = cast.step.fight.character_named(INSECT)
    assert insect is not None
    assert (insect["ac"], insect["hp"], insect["max_hp"]) == (16, 40, 40)
    assert (insect[CHOICE_KEY], insect[SLOT_KEY]) == ("Wasp", 5)
    assert cast.summon_lines() == [f"{ROWAN} summons {INSECT} (Wasp)"]


def test_the_stat_block_uses_the_spells_own_level_at_its_lowest_slot():
    # A level 4 slot: AC 11 + 4 = 15, Hit Points 30 with no level above 4.
    cast = _cast("Summon Giant Insect (Spider)", slot_level=4)

    insect = cast.step.fight.character_named(INSECT)
    assert insect is not None
    assert (insect["ac"], insect["hp"], insect["max_hp"]) == (15, 30, 30)


def test_it_takes_its_turn_right_after_its_summoners_without_rolling():
    # It shares Rowan's Initiative count, so it rolls none of its own: its
    # turn is the next one after hers, and it's still her turn.
    cast = _cast("Summon Giant Insect (Wasp)", slot_level=5)
    fight = cast.step.fight

    assert _names(fight.initiative_order) == [ROWAN, INSECT, "Orc"]
    assert fight.initiative_order[fight.current_turn_idx] is cast.rowan
    assert fight.turn_span(1) == (1, 2)
    assert "initiative" not in cast.summon_lines()[0]
    assert _names(fight.characters) == [ROWAN, INSECT, "Orc"]


def test_nothing_picked_brings_nothing_in_and_the_slot_stays_spent():
    cast = _cast(None, slot_level=5)
    step = cast.step

    assert cast.asker.asked_summons == [FORMS]
    assert _names(step.fight.characters) == [ROWAN, "Orc"]
    assert _names(step.fight.initiative_order) == [ROWAN, "Orc"]
    assert cast.summon_lines() == []
    # Rowan (Druid 20) has three level 5 slots; the cast spent one.
    assert cast.rowan["spell_slots"][5] == 2
    assert said_line(step.result.status) == (f"No summon: nothing picked for {SPELL}.")
