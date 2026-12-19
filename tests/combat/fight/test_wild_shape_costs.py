"""Features that cost a use of Wild Shape spend Wild Shape's own uses in a
fight (DI-037): they extend Wild Shape, so their picker rows count its uses
(Combat/Fight/resources.py's use_pick).

Wild Companion (SourceTexts/ClassTexts/druid.txt): "You can summon a nature
spirit that assumes an animal form to aid you. As a Magic action, you can
expend a spell slot or a use of Wild Shape to cast the Find Familiar spell
without Material components."

Symbiotic Entity (Circle of Spores, 2014): "As an action, you can expend a
use of your Wild Shape feature to awaken those spores, rather than
transforming into a beast form, and you gain temporary hit points equal to
4 times your Druid level." """

from Combat.Definitions import Phase
from Combat.Fight.asker import ScriptedAsker
from Combat.Fight.picker.effect_options import effect_options
from Combat.Fight.saves import EffectOption
from Combat.Fight.fight import Fight
from Combat.Fight.logger import RecordingLogger
from Combat.Fight.new_combatant import combatant_from_character
from Combat.Fight.resources import use_pick
from Combat.Fight.saves import CustomEffect
from Combat.Fight.step import Step
from Combat.Fight.wild_shape import wild_shape_uses_left
from tests._snapshot_helpers import build

# Circle of Spores Druid 14.
SPORES = "Y2014DruidSporesMossenRotbloomCharacterBuilder"


def _row(char: dict, name: str) -> EffectOption:
    return next(
        option
        for _, options in effect_options(char, all_spells=[])
        for option in options
        if option.name == name
    )


def _use(druid: dict, row: EffectOption) -> None:
    step = Step(
        Fight(characters=[druid], initiative_order=[druid], phase=Phase.COMBAT),
        RecordingLogger(),
        ScriptedAsker(),
    )
    assert use_pick(step, druid, CustomEffect(name=row.name, pick=row))


def test_wild_companion_paid_with_wild_shape_spends_a_use_of_it():
    druid = combatant_from_character(build(SPORES))
    before = wild_shape_uses_left(druid)

    _use(druid, _row(druid, "Wild Companion: Wild Shape"))

    assert wild_shape_uses_left(druid) == before - 1


def test_wild_companion_paid_with_a_spell_slot_leaves_wild_shape_alone():
    druid = combatant_from_character(build(SPORES))
    before = wild_shape_uses_left(druid)

    _use(druid, _row(druid, "Wild Companion: Spell Slot"))

    assert wild_shape_uses_left(druid) == before


def test_symbiotic_entity_spends_a_use_of_wild_shape():
    druid = combatant_from_character(build(SPORES))
    before = wild_shape_uses_left(druid)

    _use(druid, _row(druid, "Symbiotic Entity"))

    assert wild_shape_uses_left(druid) == before - 1


def test_symbiotic_entity_gives_4_times_the_druid_level_in_temporary_hp():
    row = _row(combatant_from_character(build(SPORES)), "Symbiotic Entity")

    assert [roll.dice.bonus for roll in row.rolls] == [4 * 14]
    assert row.condition == "Symbiotic Entity"
    assert row.duration_seconds == 10 * 60
