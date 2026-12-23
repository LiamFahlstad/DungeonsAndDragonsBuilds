"""What summon spells summon: the factories that make a spell's SummonSpec
(engine/spells/summons.py). Notes/active/summon-framework-plan.md, Appendix A,
lists which spells get one.

A summoning spell's class (content/spells/spell_classes) overrides
Spell.summons() and hands its factory to spell_summons, as a feature
overrides Feature.summons:

    class SummonBeast(ClassSpell):
        def summons(
            self, character: CharacterView, slot_level: int
        ) -> list[SummonSpec]:
            return spell_summons(self, bestial_spirit)

A factory gets the SummoningSpell (the copy's casting ability, level and
duration), not the character: the spec's `build`, `choices` and `count` get
the character when they run, but the ability a spell is cast with belongs to
that copy of the spell (a Wizard/Cleric can have a spell through either),
and a spirit's attack bonus and save DC use it.

The 2024 summon spells share one shape: a stat block whose AC, Hit Points,
attacks and damage use "the spell's level" (the slot's), with a form chosen
at each casting. spirit_spec makes that spec, SpiritCast holds one casting's
numbers, and each spell's stat block function below says only what is its
own.
"""

import dataclasses
from dataclasses import dataclass
from enum import StrEnum
from typing import Callable, Generic, TypeVar

from combat_effects.combat_effect import (
    CombatCondition,
    CombatDamage,
    TurnEdge,
    TurnOf,
)
from engine.character.view import CharacterView
from engine.creatures.combatants import (
    Alignment,
    DamageTypeEntry,
    ExtendedCombatantData,
    MonsterType,
)
from engine.creatures.monster_abilities.actions import Multiattack
from engine.creatures.monster_abilities.attacks import (
    MeleeAttack,
    MeleeOrRangedAttack,
    RangedAttack,
)
from engine.creatures.monster_abilities.base import MonsterAbility
from engine.creatures.monster_abilities.traits import (
    Flyby,
    MagicResistance,
    PackTactics,
    Regeneration,
    SpiderClimb,
)
from engine.spells.spell import Spell
from engine.spells.summons import SummonContext, SummonLifetime, SummonSpec
from rules.abilities import Ability
from rules.conditions import Condition
from rules.creatures import CreatureSize
from rules.damage import DamageType
from rules.dice import Dice
from utils.wording import plural

# ── The shared shape ─────────────────────────────────────────────────────


@dataclass(frozen=True)
class SummoningSpell:
    """What a copy of a summoning spell gives its summon: the spell's name,
    the ability it's cast with, its own level (the slot's when it isn't
    upcast), whether it needs Concentration, and how long it lasts at most
    (None: until dismissed, an Instantaneous spell such as Find Steed)."""

    name: str
    ability: Ability
    level: int
    concentration: bool
    duration_seconds: int | None


SpellSummonFactory = Callable[[SummoningSpell], SummonSpec]


def spell_summons(spell: Spell, factory: SpellSummonFactory) -> list[SummonSpec]:
    """What `spell` summons, made by `factory`. Nothing for a copy with no
    casting ability (the game's copy, cast by someone who doesn't know the
    spell): its creature's attack bonus is the caster's spell attack
    modifier with the ability the spell is cast with."""
    ability = spell.spell_casting_ability
    if ability is None:
        return []
    duration = spell.duration_spec
    seconds = duration.seconds
    return [
        factory(
            SummoningSpell(
                name=spell.name,
                ability=ability,
                level=spell.level,
                concentration=duration.concentration,
                duration_seconds=seconds if seconds else None,
            )
        )
    ]


Form = TypeVar("Form", bound=StrEnum)


@dataclass(frozen=True)
class SpiritCast(Generic[Form]):
    """One casting's numbers a summoned stat block uses: the form chosen,
    the spell's own level and the slot's ("the spell's level" in the stat
    block), and the caster's spell attack modifier, spell save DC and
    spellcasting ability modifier."""

    form: Form
    spell_level: int
    level: int
    attack_bonus: int
    save_dc: int
    ability_modifier: int

    @property
    def levels_above(self) -> int:
        """How many levels the slot is above the spell's own."""
        return self.level - self.spell_level

    def damage(self, dice: str, damage_type: DamageType) -> CombatDamage:
        """`dice` plus the spell's level: "1d8 + 4 + the spell's level"."""
        return CombatDamage(Dice.parse(dice) + self.level, damage_type)

    def multiattack(
        self, creature: str, attacks: str, extra_ruling: str = ""
    ) -> Multiattack:
        """ "The <creature> makes a number of <attacks> equal to half this
        spell's level (round down)", with the number worked out, then
        `extra_ruling` ("It also uses Breath Weapon.")."""
        return Multiattack(
            creature_name=creature,
            attacks_text=plural(self.level // 2, attacks),
            extra_ruling=extra_ruling,
        )

    def melee(
        self,
        name: str,
        damage: tuple[CombatDamage, ...],
        reach_ft: int = 5,
        ruling: str = "",
        hit_conditions: tuple[CombatCondition, ...] = (),
    ) -> MeleeAttack:
        """A melee attack whose bonus is the caster's spell attack modifier."""
        return MeleeAttack(
            name=name,
            attack_bonus=self.attack_bonus,
            reach_ft=reach_ft,
            damage=damage,
            additional_ruling=ruling,
            hit_conditions=hit_conditions,
        )

    def ranged(
        self,
        name: str,
        damage: tuple[CombatDamage, ...],
        range_ft: int,
        ruling: str = "",
    ) -> RangedAttack:
        """A ranged attack whose bonus is the caster's spell attack modifier."""
        return RangedAttack(
            name=name,
            attack_bonus=self.attack_bonus,
            range_ft=range_ft,
            damage=damage,
            additional_ruling=ruling,
        )

    def save_text(self, ability: str, targets: str, failure: str) -> str:
        """A saving throw against the caster's spell save DC, as a stat
        block writes it."""
        return (
            f"{ability} Saving Throw: DC {self.save_dc}, {targets}."
            f" Failure: {failure}."
        )


def _cast(
    character: CharacterView,
    ctx: SummonContext,
    spell: SummoningSpell,
    forms: type[Form],
) -> SpiritCast[Form]:
    """The numbers `character`'s casting of `spell` with `ctx` gives its
    stat block. No choice is the first form; no slot is the spell's own
    level."""
    form = list(forms)[0] if ctx.choice is None else forms(ctx.choice)
    level = spell.level if ctx.slot_level is None else ctx.slot_level
    if level < spell.level:
        raise ValueError(
            f"{spell.name} is level {spell.level}; it can't be cast with a"
            f" level {level} slot"
        )
    return SpiritCast(
        form=form,
        spell_level=spell.level,
        level=level,
        attack_bonus=character.calculate_attack_bonus_for_ability(spell.ability),
        save_dc=character.calculate_difficulty_class_for_ability(spell.ability),
        ability_modifier=character.get_ability_modifier(spell.ability),
    )


def spirit_spec(
    spell: SummoningSpell,
    name: str,
    forms: type[Form],
    form_label: str,
    stat_block: Callable[[SpiritCast[Form]], ExtendedCombatantData],
) -> SummonSpec:
    """The spec of a spell that summons one creature of `name` in one of
    `forms` (its choices, under `form_label`), built by `stat_block` from
    the casting's numbers. It lasts as long as the spell: with
    Concentration, up to the spell's duration; else until dismissed."""

    def build(character: CharacterView, ctx: SummonContext) -> ExtendedCombatantData:
        return stat_block(_cast(character, ctx, spell, forms))

    def choices(character: CharacterView) -> list[str]:
        return [form.value for form in forms]

    if spell.concentration:
        lifetime = SummonLifetime.CONCENTRATION
    else:
        lifetime = SummonLifetime.UNTIL_DISMISSED
    return SummonSpec(
        name=name,
        build=build,
        choices=choices,
        choice_label=form_label,
        lifetime=lifetime,
        duration_seconds=spell.duration_seconds,
    )


def _scores(
    strength: int,
    dexterity: int,
    constitution: int,
    intelligence: int,
    wisdom: int,
    charisma: int,
) -> dict[str, int]:
    return {
        Ability.STRENGTH: strength,
        Ability.DEXTERITY: dexterity,
        Ability.CONSTITUTION: constitution,
        Ability.INTELLIGENCE: intelligence,
        Ability.WISDOM: wisdom,
        Ability.CHARISMA: charisma,
    }


def _types(*damage_types: DamageType) -> list[DamageTypeEntry]:
    return [DamageTypeEntry(damage_types=list(damage_types))]


def _until_its_next_turn_ends(condition: Condition) -> CombatCondition:
    return CombatCondition(condition, until=(TurnEdge.END, TurnOf.TARGET))


# ── Summon Beast ─────────────────────────────────────────────────────────


class BeastEnvironment(StrEnum):
    AIR = "Air"
    LAND = "Land"
    WATER = "Water"


def _bestial_spirit(cast: SpiritCast[BeastEnvironment]) -> ExtendedCombatantData:
    air = cast.form is BeastEnvironment.AIR
    traits: list[MonsterAbility] = []
    if air:
        traits.append(Flyby(creature_name="spirit"))
    else:
        traits.append(PackTactics(creature_name="spirit"))
    if cast.form is BeastEnvironment.WATER:
        traits.append(
            MonsterAbility(
                name="Water Breathing",
                description="The spirit can breathe only underwater.",
            )
        )
    return ExtendedCombatantData(
        combatant_type="Bestial Spirit",
        # 20 (Air only) or 30 (Land and Water only) + 5 for each spell level above 2.
        hp=(20 if air else 30) + 5 * cast.levels_above,
        ac=11 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(18, 11, 16, 4, 14, 5),
        cr="None",
        monster_type=MonsterType.BEAST,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.SMALL,
        speed_ground_ft=30,
        speed_climb_ft=30 if cast.form is BeastEnvironment.LAND else None,
        speed_fly_ft=60 if air else None,
        speed_swim_ft=30 if cast.form is BeastEnvironment.WATER else None,
        senses="Darkvision 60 ft., Passive Perception 12",
        darkvision_ft=60,
        passive_perception=12,
        languages="Understands the languages you know",
        traits=traits,
        actions=[
            cast.multiattack("spirit", "Rend attack"),
            cast.melee("Rend", (cast.damage("1d8 + 4", DamageType.PIERCING),)),
        ],
    )


def bestial_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(
        spell, "Bestial Spirit", BeastEnvironment, "Environment", _bestial_spirit
    )


# ── Find Steed ───────────────────────────────────────────────────────────


class SteedType(StrEnum):
    CELESTIAL = "Celestial"
    FEY = "Fey"
    FIEND = "Fiend"


_STEED_MONSTER_TYPE = {
    SteedType.CELESTIAL: MonsterType.CELESTIAL,
    SteedType.FEY: MonsterType.FEY,
    SteedType.FIEND: MonsterType.FIEND,
}
# Otherworldly Slam: Radiant (Celestial), Psychic (Fey), or Necrotic (Fiend).
_STEED_SLAM_DAMAGE = {
    SteedType.CELESTIAL: DamageType.RADIANT,
    SteedType.FEY: DamageType.PSYCHIC,
    SteedType.FIEND: DamageType.NECROTIC,
}
# Its Bonus Action, which recharges after a Long Rest.
_STEED_BONUS_ACTION = {
    SteedType.CELESTIAL: "Healing Touch",
    SteedType.FEY: "Fey Step",
    SteedType.FIEND: "Fell Glare",
}


def _steed_bonus_action(cast: SpiritCast[SteedType]) -> MonsterAbility:
    if cast.form is SteedType.CELESTIAL:
        what = (
            "One creature within 5 feet of the steed regains Hit Points equal"
            f" to {Dice.parse('2d8') + cast.level}."
        )
    elif cast.form is SteedType.FEY:
        what = (
            "The steed teleports, along with its rider, to an unoccupied space"
            " of your choice up to 60 feet away from itself."
        )
    else:
        what = cast.save_text(
            "Wisdom",
            "one creature within 60 feet the steed can see",
            "Frightened until the end of your next turn",
        )
    return MonsterAbility(
        name=f"{_STEED_BONUS_ACTION[cast.form]} (Recharges after a Long Rest)",
        description=what,
        per_day=1,
    )


def _otherworldly_steed(cast: SpiritCast[SteedType]) -> ExtendedCombatantData:
    return ExtendedCombatantData(
        combatant_type="Otherworldly Steed",
        hp=5 + 10 * cast.level,
        ac=10 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(18, 12, 14, 6, 12, 8),
        cr="None",
        monster_type=_STEED_MONSTER_TYPE[cast.form],
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.LARGE,
        speed_ground_ft=60,
        # "Fly 60 ft. (requires level 4+ spell)".
        speed_fly_ft=60 if cast.level >= 4 else None,
        senses="Passive Perception 11",
        passive_perception=11,
        languages="Telepathy 1 mile (works only with you)",
        traits=[
            MonsterAbility(
                name="Life Bond",
                description=(
                    "When you regain Hit Points from a level 1+ spell, the steed"
                    " regains the same number of Hit Points if you're within 5"
                    " feet of it."
                ),
            )
        ],
        actions=[
            cast.melee(
                "Otherworldly Slam",
                (cast.damage("1d8", _STEED_SLAM_DAMAGE[cast.form]),),
            )
        ],
        bonus_actions=[_steed_bonus_action(cast)],
    )


def otherworldly_steed(spell: SummoningSpell) -> SummonSpec:
    spec = spirit_spec(
        spell, "Otherworldly Steed", SteedType, "Creature Type", _otherworldly_steed
    )
    # "The steed disappears if it drops to 0 Hit Points or if you die."
    return dataclasses.replace(spec, drops_with_owner=True)


# ── Summon Fey ───────────────────────────────────────────────────────────


class FeyMood(StrEnum):
    FUMING = "Fuming"
    MIRTHFUL = "Mirthful"
    TRICKSY = "Tricksy"


def _fey_step_effect(cast: SpiritCast[FeyMood]) -> str:
    if cast.form is FeyMood.FUMING:
        return (
            "The spirit has Advantage on the next attack roll it makes before"
            " the end of this turn."
        )
    if cast.form is FeyMood.MIRTHFUL:
        return cast.save_text(
            "Wisdom",
            "one creature the spirit can see within 10 feet of itself",
            "The target is Charmed by you and the spirit for 1 minute or until"
            " the target takes any damage",
        )
    return (
        "The spirit fills a 10-foot Cube within 5 feet of it with magical"
        " Darkness, which lasts until the end of its next turn."
    )


def _fey_spirit(cast: SpiritCast[FeyMood]) -> ExtendedCombatantData:
    return ExtendedCombatantData(
        combatant_type="Fey Spirit",
        hp=30 + 10 * cast.levels_above,
        ac=12 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(13, 16, 14, 14, 11, 16),
        cr="None",
        monster_type=MonsterType.FEY,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.SMALL,
        speed_ground_ft=30,
        speed_fly_ft=30,
        condition_immunities=[Condition.CHARMED],
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Sylvan, understands the languages you know",
        actions=[
            cast.multiattack("spirit", "Fey Blade attack"),
            cast.melee("Fey Blade", (cast.damage("2d6 + 3", DamageType.FORCE),)),
        ],
        bonus_actions=[
            MonsterAbility(
                name=f"Fey Step ({cast.form.value})",
                description=(
                    "The spirit magically teleports up to 30 feet to an"
                    " unoccupied space it can see. Then: " + _fey_step_effect(cast)
                ),
            )
        ],
    )


def fey_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(spell, "Fey Spirit", FeyMood, "Mood", _fey_spirit)


# ── Summon Undead ────────────────────────────────────────────────────────


class UndeadForm(StrEnum):
    GHOSTLY = "Ghostly"
    PUTRID = "Putrid"
    SKELETAL = "Skeletal"


def _undead_attack(cast: SpiritCast[UndeadForm]) -> MeleeAttack | RangedAttack:
    if cast.form is UndeadForm.GHOSTLY:
        return cast.melee(
            "Deathly Touch",
            (cast.damage("1d8 + 3", DamageType.NECROTIC),),
            ruling="The target has the Frightened condition until the end of its next turn.",
            hit_conditions=(_until_its_next_turn_ends(Condition.FRIGHTENED),),
        )
    if cast.form is UndeadForm.SKELETAL:
        return cast.ranged(
            "Grave Bolt", (cast.damage("2d4 + 3", DamageType.NECROTIC),), range_ft=150
        )
    return cast.melee(
        "Rotting Claw",
        (cast.damage("1d6 + 3", DamageType.SLASHING),),
        ruling=(
            "If the target has the Poisoned condition, it has the Paralyzed"
            " condition until the end of its next turn."
        ),
    )


def _undead_traits(cast: SpiritCast[UndeadForm]) -> list[MonsterAbility]:
    if cast.form is UndeadForm.PUTRID:
        aura = cast.save_text(
            "Constitution",
            "any creature (other than you) that starts its turn within a 5-foot"
            " Emanation originating from the spirit",
            "The creature has the Poisoned condition until the start of its"
            " next turn",
        )
        return [MonsterAbility(name="Festering Aura", description=aura)]
    if cast.form is UndeadForm.GHOSTLY:
        passage = (
            "The spirit can move through other creatures and objects as if they"
            " were Difficult Terrain. If it ends its turn inside an object, it"
            " is shunted to the nearest unoccupied space and takes 1d10 Force"
            " damage for every 5 feet traveled."
        )
        return [MonsterAbility(name="Incorporeal Passage", description=passage)]
    return []


def _undead_spirit(cast: SpiritCast[UndeadForm]) -> ExtendedCombatantData:
    ghostly = cast.form is UndeadForm.GHOSTLY
    skeletal = cast.form is UndeadForm.SKELETAL
    return ExtendedCombatantData(
        combatant_type="Undead Spirit",
        # 30 (Ghostly and Putrid only) or 20 (Skeletal only) + 10 for each
        # spell level above 3.
        hp=(20 if skeletal else 30) + 10 * cast.levels_above,
        ac=11 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(12, 16, 15, 4, 10, 9),
        cr="None",
        monster_type=MonsterType.UNDEAD,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.MEDIUM,
        speed_ground_ft=30,
        speed_fly_ft=40 if ghostly else None,
        hover=ghostly,
        damage_immunities=_types(DamageType.NECROTIC, DamageType.POISON),
        condition_immunities=[
            Condition.EXHAUSTION,
            Condition.FRIGHTENED,
            Condition.PARALYZED,
            Condition.POISONED,
        ],
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Understands the languages you know",
        traits=_undead_traits(cast),
        actions=[cast.multiattack("spirit", "attack"), _undead_attack(cast)],
    )


def undead_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(spell, "Undead Spirit", UndeadForm, "Form", _undead_spirit)


# ── Giant Insect ─────────────────────────────────────────────────────────


class InsectForm(StrEnum):
    CENTIPEDE = "Centipede"
    SPIDER = "Spider"
    WASP = "Wasp"


def _giant_insect(cast: SpiritCast[InsectForm]) -> ExtendedCombatantData:
    actions: list[MonsterAbility] = [
        cast.multiattack("insect", "attack"),
        cast.melee(
            "Poison Jab",
            (
                cast.damage("1d6 + 3", DamageType.PIERCING),
                CombatDamage("1d4", DamageType.POISON),
            ),
            reach_ft=10,
        ),
    ]
    if cast.form is InsectForm.SPIDER:
        actions.append(
            cast.ranged(
                "Web Bolt",
                (cast.damage("1d10 + 3", DamageType.BLUDGEONING),),
                range_ft=60,
                ruling=(
                    "The target's Speed is reduced to 0 until the start of the"
                    " insect's next turn."
                ),
            )
        )
    bonus_actions: list[MonsterAbility] = []
    if cast.form is InsectForm.CENTIPEDE:
        spew = cast.save_text(
            "Constitution",
            "one creature the insect can see within 10 feet",
            "The target has the Poisoned condition until the start of the"
            " insect's next turn",
        )
        bonus_actions.append(MonsterAbility(name="Venomous Spew", description=spew))
    return ExtendedCombatantData(
        combatant_type="Giant Insect",
        hp=30 + 10 * cast.levels_above,
        ac=11 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(17, 13, 15, 4, 14, 3),
        cr="None",
        monster_type=MonsterType.BEAST,
        alignment=Alignment.UNALIGNED,
        size=CreatureSize.LARGE,
        speed_ground_ft=40,
        speed_climb_ft=40,
        speed_fly_ft=40 if cast.form is InsectForm.WASP else None,
        senses="Darkvision 60 ft., Passive Perception 12",
        darkvision_ft=60,
        passive_perception=12,
        languages="Understands the languages you know",
        traits=[SpiderClimb(creature_name="insect")],
        actions=actions,
        bonus_actions=bonus_actions,
    )


def giant_insect(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(spell, "Giant Insect", InsectForm, "Form", _giant_insect)


# ── Summon Aberration ────────────────────────────────────────────────────


class AberrationKind(StrEnum):
    BEHOLDERKIN = "Beholderkin"
    MIND_FLAYER = "Mind Flayer"
    SLAAD = "Slaad"


def _aberrant_attack(
    cast: SpiritCast[AberrationKind],
) -> MeleeAttack | RangedAttack:
    if cast.form is AberrationKind.SLAAD:
        return cast.melee(
            "Claw",
            (cast.damage("1d10 + 3", DamageType.SLASHING),),
            ruling=(
                "The target can't regain Hit Points until the start of the"
                " spirit's next turn."
            ),
        )
    if cast.form is AberrationKind.BEHOLDERKIN:
        return cast.ranged(
            "Eye Ray", (cast.damage("1d8 + 3", DamageType.PSYCHIC),), range_ft=150
        )
    return cast.melee("Psychic Slam", (cast.damage("1d8 + 3", DamageType.PSYCHIC),))


def _aberrant_traits(cast: SpiritCast[AberrationKind]) -> list[MonsterAbility]:
    if cast.form is AberrationKind.SLAAD:
        return [Regeneration(creature_name="spirit", hp=5)]
    if cast.form is AberrationKind.MIND_FLAYER:
        aura = (
            "At the start of each of the spirit's turns, the spirit emits"
            " psionic energy if it doesn't have the Incapacitated condition. "
            + cast.save_text(
                "Wisdom",
                "each creature (other than you) within 5 feet of the spirit",
                "2d6 Psychic damage",
            )
        )
        return [MonsterAbility(name="Whispering Aura", description=aura)]
    return []


def _aberrant_spirit(cast: SpiritCast[AberrationKind]) -> ExtendedCombatantData:
    beholderkin = cast.form is AberrationKind.BEHOLDERKIN
    return ExtendedCombatantData(
        combatant_type="Aberrant Spirit",
        hp=40 + 10 * cast.levels_above,
        ac=11 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(16, 10, 15, 16, 10, 6),
        cr="None",
        monster_type=MonsterType.ABERRATION,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.MEDIUM,
        speed_ground_ft=30,
        speed_fly_ft=30 if beholderkin else None,
        hover=beholderkin,
        damage_immunities=_types(DamageType.PSYCHIC),
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Deep Speech, understands the languages you know",
        traits=_aberrant_traits(cast),
        actions=[cast.multiattack("spirit", "attack"), _aberrant_attack(cast)],
    )


def aberrant_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(
        spell, "Aberrant Spirit", AberrationKind, "Kind", _aberrant_spirit
    )


# ── Summon Construct ─────────────────────────────────────────────────────


class ConstructMaterial(StrEnum):
    CLAY = "Clay"
    METAL = "Metal"
    STONE = "Stone"


def _construct_traits(cast: SpiritCast[ConstructMaterial]) -> list[MonsterAbility]:
    if cast.form is ConstructMaterial.METAL:
        heat = (
            "A creature that hits the spirit with a melee attack or that starts"
            " its turn in a grapple with the spirit takes 1d10 Fire damage."
        )
        return [MonsterAbility(name="Heated Body", description=heat)]
    if cast.form is ConstructMaterial.STONE:
        lethargy = (
            "When a creature starts its turn within 10 feet of the spirit, the"
            " spirit can target it with magical energy if the spirit can see it. "
            + cast.save_text(
                "Wisdom",
                "the target",
                "Until the start of its next turn, the target can't make"
                " Opportunity Attacks, and its Speed is halved",
            )
        )
        return [MonsterAbility(name="Stony Lethargy", description=lethargy)]
    return []


def _construct_spirit(cast: SpiritCast[ConstructMaterial]) -> ExtendedCombatantData:
    reactions: list[MonsterAbility] = []
    if cast.form is ConstructMaterial.CLAY:
        lashing = (
            "Trigger: The spirit takes damage from a creature. Response: The"
            " spirit makes a Slam attack against that creature if possible, or"
            " the spirit moves up to half its Speed toward that creature without"
            " provoking Opportunity Attacks."
        )
        reactions.append(MonsterAbility(name="Berserk Lashing", description=lashing))
    return ExtendedCombatantData(
        combatant_type="Construct Spirit",
        hp=40 + 15 * cast.levels_above,
        ac=13 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(18, 10, 18, 14, 11, 5),
        cr="None",
        monster_type=MonsterType.CONSTRUCT,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.MEDIUM,
        speed_ground_ft=30,
        damage_resistances=_types(DamageType.POISON),
        condition_immunities=[
            Condition.CHARMED,
            Condition.EXHAUSTION,
            Condition.FRIGHTENED,
            Condition.PARALYZED,
            Condition.POISONED,
        ],
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Understands the languages you know",
        traits=_construct_traits(cast),
        actions=[
            cast.multiattack("spirit", "Slam attack"),
            cast.melee("Slam", (cast.damage("1d8 + 4", DamageType.BLUDGEONING),)),
        ],
        reactions=reactions,
    )


def construct_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(
        spell, "Construct Spirit", ConstructMaterial, "Material", _construct_spirit
    )


# ── Summon Elemental ─────────────────────────────────────────────────────


class Element(StrEnum):
    AIR = "Air"
    EARTH = "Earth"
    FIRE = "Fire"
    WATER = "Water"


# Slam: Bludgeoning (Earth only), Cold (Water only), Lightning (Air only),
# or Fire (Fire only).
_ELEMENTAL_SLAM_DAMAGE = {
    Element.AIR: DamageType.LIGHTNING,
    Element.EARTH: DamageType.BLUDGEONING,
    Element.FIRE: DamageType.FIRE,
    Element.WATER: DamageType.COLD,
}
# Resistances: Acid (Water only); Lightning and Thunder (Air only);
# Piercing and Slashing (Earth only).
_ELEMENTAL_RESISTANCES = {
    Element.AIR: (DamageType.LIGHTNING, DamageType.THUNDER),
    Element.EARTH: (DamageType.PIERCING, DamageType.SLASHING),
    Element.FIRE: (),
    Element.WATER: (DamageType.ACID,),
}


def _elemental_spirit(cast: SpiritCast[Element]) -> ExtendedCombatantData:
    traits: list[MonsterAbility] = []
    if cast.form is not Element.EARTH:
        amorphous = (
            "The spirit can move through a space as narrow as 1 inch wide"
            " without it counting as Difficult Terrain."
        )
        traits.append(MonsterAbility(name="Amorphous Form", description=amorphous))
    resistances = _ELEMENTAL_RESISTANCES[cast.form]
    # Immunities: Fire (Fire only), Poison.
    immunities = [DamageType.POISON]
    if cast.form is Element.FIRE:
        immunities.insert(0, DamageType.FIRE)
    return ExtendedCombatantData(
        combatant_type="Elemental Spirit",
        hp=50 + 10 * cast.levels_above,
        ac=11 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(18, 15, 17, 4, 10, 16),
        cr="None",
        monster_type=MonsterType.ELEMENTAL,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.MEDIUM,
        speed_ground_ft=40,
        speed_burrow_ft=40 if cast.form is Element.EARTH else None,
        speed_fly_ft=40 if cast.form is Element.AIR else None,
        hover=cast.form is Element.AIR,
        speed_swim_ft=40 if cast.form is Element.WATER else None,
        damage_resistances=_types(*resistances) if resistances else [],
        damage_immunities=_types(*immunities),
        condition_immunities=[
            Condition.EXHAUSTION,
            Condition.PARALYZED,
            Condition.PETRIFIED,
            Condition.POISONED,
        ],
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Primordial, understands the languages you know",
        traits=traits,
        actions=[
            cast.multiattack("spirit", "Slam attack"),
            cast.melee(
                "Slam",
                (cast.damage("1d10 + 4", _ELEMENTAL_SLAM_DAMAGE[cast.form]),),
            ),
        ],
    )


def elemental_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(spell, "Elemental Spirit", Element, "Element", _elemental_spirit)


# ── Animate Objects ──────────────────────────────────────────────────────


class ObjectSize(StrEnum):
    MEDIUM_OR_SMALLER = "Medium or smaller"
    LARGE = "Large"
    HUGE = "Huge"


@dataclass(frozen=True)
class _ObjectSizeRules:
    """One size's row of the Animated Object stat block and spell."""

    size: CreatureSize
    # How many objects it counts as toward the maximum.
    counts_as: int
    hp: int
    # The Slam's Force damage before "+ your spellcasting ability modifier".
    slam: Dice
    adds_ability_modifier: bool
    # What the Slam gains for each slot level above 5.
    per_level_above: Dice


_OBJECT_SIZES = {
    # The Hit Points of a Large (20) and a Huge (40) object are the 2024
    # Player's Handbook's; the spell's text in this repo leaves them out.
    ObjectSize.MEDIUM_OR_SMALLER: _ObjectSizeRules(
        CreatureSize.MEDIUM, 1, 10, Dice.parse("1d4 + 3"), False, Dice.parse("1d4")
    ),
    ObjectSize.LARGE: _ObjectSizeRules(
        CreatureSize.LARGE, 2, 20, Dice.parse("2d6 + 3"), True, Dice.parse("1d6")
    ),
    ObjectSize.HUGE: _ObjectSizeRules(
        CreatureSize.HUGE, 3, 40, Dice.parse("2d12 + 3"), True, Dice.parse("1d12")
    ),
}


def _animated_object(cast: SpiritCast[ObjectSize]) -> ExtendedCombatantData:
    rules = _OBJECT_SIZES[cast.form]
    slam = rules.slam + rules.per_level_above * cast.levels_above
    if rules.adds_ability_modifier:
        slam = slam + cast.ability_modifier
    return ExtendedCombatantData(
        combatant_type="Animated Object",
        hp=rules.hp,
        ac=15,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(16, 10, 10, 3, 3, 1),
        cr="None",
        monster_type=MonsterType.CONSTRUCT,
        alignment=Alignment.UNALIGNED,
        size=rules.size,
        speed_ground_ft=30,
        damage_immunities=_types(DamageType.POISON, DamageType.PSYCHIC),
        condition_immunities=[
            Condition.CHARMED,
            Condition.EXHAUSTION,
            Condition.FRIGHTENED,
            Condition.PARALYZED,
            Condition.POISONED,
        ],
        senses="Blindsight 30 ft., Passive Perception 6",
        blindsight_ft=30,
        passive_perception=6,
        languages="Understands the languages you know",
        actions=[cast.melee("Slam", (CombatDamage(slam, DamageType.FORCE),))],
    )


def animated_object(spell: SummoningSpell) -> SummonSpec:
    """As many objects of one size as the caster's spellcasting ability
    modifier allows (a Large one counts as two, a Huge one as three): a
    size is offered only if one of it fits."""

    def most(character: CharacterView, size: ObjectSize) -> int:
        maximum = character.get_ability_modifier(spell.ability)
        return max(maximum, 0) // _OBJECT_SIZES[size].counts_as

    def sizes_that_fit(character: CharacterView) -> list[str]:
        return [size.value for size in ObjectSize if most(character, size) > 0]

    def count(character: CharacterView, ctx: SummonContext) -> int:
        size = (
            ObjectSize.MEDIUM_OR_SMALLER
            if ctx.choice is None
            else ObjectSize(ctx.choice)
        )
        return most(character, size)

    spec = spirit_spec(spell, "Animated Object", ObjectSize, "Size", _animated_object)
    # One cast can animate several objects, so there's no one-at-a-time limit.
    return dataclasses.replace(spec, choices=sizes_that_fit, count=count, max_out=None)


# ── Summon Celestial ─────────────────────────────────────────────────────


class CelestialKind(StrEnum):
    AVENGER = "Avenger"
    DEFENDER = "Defender"


def _celestial_attack(cast: SpiritCast[CelestialKind]) -> MeleeAttack | RangedAttack:
    if cast.form is CelestialKind.AVENGER:
        return cast.ranged(
            "Radiant Bow", (cast.damage("2d6 + 2", DamageType.RADIANT),), range_ft=600
        )
    return cast.melee(
        "Radiant Mace",
        (cast.damage("1d10 + 3", DamageType.RADIANT),),
        ruling=(
            "The spirit can choose itself or another creature it can see within"
            " 10 feet of the target. The chosen creature gains 1d10 Temporary"
            " Hit Points."
        ),
    )


def _celestial_spirit(cast: SpiritCast[CelestialKind]) -> ExtendedCombatantData:
    healing = (
        "The spirit touches another creature. The target regains Hit Points"
        f" equal to {Dice.parse('2d8') + cast.level}."
    )
    return ExtendedCombatantData(
        combatant_type="Celestial Spirit",
        hp=40 + 10 * cast.levels_above,
        # AC 11 + the spell's level + 2 (Defender only).
        ac=11 + cast.level + (2 if cast.form is CelestialKind.DEFENDER else 0),
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(16, 14, 16, 10, 14, 16),
        cr="None",
        monster_type=MonsterType.CELESTIAL,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.LARGE,
        speed_ground_ft=30,
        speed_fly_ft=40,
        damage_resistances=_types(DamageType.RADIANT),
        condition_immunities=[Condition.CHARMED, Condition.FRIGHTENED],
        senses="Darkvision 60 ft., Passive Perception 12",
        darkvision_ft=60,
        passive_perception=12,
        languages="Celestial, understands the languages you know",
        actions=[
            cast.multiattack("spirit", "attack"),
            _celestial_attack(cast),
            MonsterAbility(name="Healing Touch (1/Day)", description=healing),
        ],
    )


def celestial_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(
        spell, "Celestial Spirit", CelestialKind, "Kind", _celestial_spirit
    )


# ── Summon Dragon ────────────────────────────────────────────────────────


class DraconicBreath(StrEnum):
    """The damage type of its Breath Weapon, one of its Resistances, chosen
    when the spell is cast."""

    ACID = "Acid"
    COLD = "Cold"
    FIRE = "Fire"
    LIGHTNING = "Lightning"
    POISON = "Poison"


_DRACONIC_BREATH_DAMAGE = {
    DraconicBreath.ACID: DamageType.ACID,
    DraconicBreath.COLD: DamageType.COLD,
    DraconicBreath.FIRE: DamageType.FIRE,
    DraconicBreath.LIGHTNING: DamageType.LIGHTNING,
    DraconicBreath.POISON: DamageType.POISON,
}


def _draconic_spirit(cast: SpiritCast[DraconicBreath]) -> ExtendedCombatantData:
    breath = (
        cast.save_text(
            "Dexterity",
            "each creature in a 30-foot Cone",
            f"2d6 {cast.form.value} damage",
        )
        + " Success: Half damage."
    )
    shared = (
        "When you summon the spirit, choose one of its Resistances. You have"
        " Resistance to the chosen damage type until the spell ends."
    )
    return ExtendedCombatantData(
        combatant_type="Draconic Spirit",
        hp=50 + 10 * cast.levels_above,
        ac=14 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(19, 14, 17, 10, 14, 14),
        cr="None",
        monster_type=MonsterType.DRAGON,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.LARGE,
        speed_ground_ft=30,
        speed_fly_ft=60,
        speed_swim_ft=30,
        damage_resistances=_types(*_DRACONIC_BREATH_DAMAGE.values()),
        condition_immunities=[
            Condition.CHARMED,
            Condition.FRIGHTENED,
            Condition.POISONED,
        ],
        senses="Blindsight 30 ft., Darkvision 60 ft., Passive Perception 12",
        blindsight_ft=30,
        darkvision_ft=60,
        passive_perception=12,
        languages="Draconic, understands the languages you know",
        traits=[MonsterAbility(name="Shared Resistances", description=shared)],
        actions=[
            cast.multiattack(
                "spirit", "Rend attack", extra_ruling="It also uses Breath Weapon."
            ),
            cast.melee(
                "Rend", (cast.damage("1d6 + 4", DamageType.PIERCING),), reach_ft=10
            ),
            MonsterAbility(name="Breath Weapon", description=breath),
        ],
    )


def draconic_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(
        spell, "Draconic Spirit", DraconicBreath, "Breath Weapon", _draconic_spirit
    )


# ── Summon Fiend ─────────────────────────────────────────────────────────


class FiendKind(StrEnum):
    DEMON = "Demon"
    DEVIL = "Devil"
    YUGOLOTH = "Yugoloth"


# 50 (Demon only), 40 (Devil only), or 60 (Yugoloth only).
_FIEND_HP = {FiendKind.DEMON: 50, FiendKind.DEVIL: 40, FiendKind.YUGOLOTH: 60}


def _fiendish_attack(cast: SpiritCast[FiendKind]) -> MonsterAbility:
    if cast.form is FiendKind.DEMON:
        return cast.melee("Bite", (cast.damage("1d12 + 3", DamageType.NECROTIC),))
    if cast.form is FiendKind.YUGOLOTH:
        return cast.melee(
            "Claws",
            (cast.damage("1d8 + 3", DamageType.SLASHING),),
            ruling=(
                "Immediately after the attack hits or misses, the spirit can"
                " teleport up to 30 feet to an unoccupied space it can see."
            ),
        )
    return MeleeOrRangedAttack(
        name="Fiery Strike",
        attack_bonus=cast.attack_bonus,
        reach_ft=5,
        range_ft=150,
        damage=(cast.damage("2d6 + 3", DamageType.FIRE),),
    )


def _fiendish_traits(cast: SpiritCast[FiendKind]) -> list[MonsterAbility]:
    traits: list[MonsterAbility] = []
    if cast.form is FiendKind.DEMON:
        throes = (
            "When the spirit drops to 0 Hit Points or the spell ends, the spirit"
            " explodes. "
            + cast.save_text(
                "Dexterity",
                "each creature in a 10-foot Emanation originating from the spirit",
                f"{Dice.parse('2d10') + cast.level} Fire damage",
            )
            + " Success: Half damage."
        )
        traits.append(MonsterAbility(name="Death Throes", description=throes))
    if cast.form is FiendKind.DEVIL:
        sight = "Magical Darkness doesn't impede the spirit's Darkvision."
        traits.append(MonsterAbility(name="Devil's Sight", description=sight))
    traits.append(MagicResistance(creature_name="spirit"))
    return traits


def _fiendish_spirit(cast: SpiritCast[FiendKind]) -> ExtendedCombatantData:
    return ExtendedCombatantData(
        combatant_type="Fiendish Spirit",
        hp=_FIEND_HP[cast.form] + 15 * cast.levels_above,
        ac=12 + cast.level,
        temp_hp=0,
        conditions=[],
        ability_scores=_scores(13, 16, 15, 10, 10, 16),
        cr="None",
        monster_type=MonsterType.FIEND,
        alignment=Alignment.NEUTRAL,
        size=CreatureSize.LARGE,
        speed_ground_ft=40,
        speed_climb_ft=40 if cast.form is FiendKind.DEMON else None,
        speed_fly_ft=60 if cast.form is FiendKind.DEVIL else None,
        damage_resistances=_types(DamageType.FIRE),
        damage_immunities=_types(DamageType.POISON),
        condition_immunities=[Condition.POISONED],
        senses="Darkvision 60 ft., Passive Perception 10",
        darkvision_ft=60,
        passive_perception=10,
        languages="Abyssal, Infernal, Telepathy 60 ft.",
        traits=_fiendish_traits(cast),
        actions=[cast.multiattack("spirit", "attack"), _fiendish_attack(cast)],
    )


def fiendish_spirit(spell: SummoningSpell) -> SummonSpec:
    return spirit_spec(spell, "Fiendish Spirit", FiendKind, "Kind", _fiendish_spirit)
