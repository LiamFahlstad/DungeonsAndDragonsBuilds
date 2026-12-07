"""A creature's stat-block abilities: the free-form MonsterAbility and the
structured subclasses that write the standard stat-block sentence from their
fields. Import them from here; the modules are an internal grouping."""

from Model.Creatures.MonsterAbilities.Actions import (
    CastSpellLegendaryAction,
    Multiattack,
    NamedAttackAction,
    NimbleEscape,
    Pounce,
    Rampage,
)
from Model.Creatures.MonsterAbilities.Attacks import (
    AttackAbility,
    MeleeAttack,
    MeleeOrRangedAttack,
    RangedAttack,
)
from Model.Creatures.MonsterAbilities.Base import (
    AbilityOptions,
    AbilityUse,
    MonsterAbility,
    MonsterCast,
    ability_arguments,
    builds_its_effects,
    stated_reach_and_range,
)
from Model.Creatures.MonsterAbilities.SavingThrows import SavingThrowEffect
from Model.Creatures.MonsterAbilities.Traits import (
    Amphibious,
    Flyby,
    Illumination,
    LegendaryResistance,
    MagicResistance,
    PackTactics,
    PrimalBond,
    Regeneration,
    SiegeMonster,
    SpiderClimb,
    SunlightSensitivity,
    TinySwarm,
    WaterBreathing,
    WebWalker,
)

__all__ = [
    "AbilityOptions",
    "AbilityUse",
    "Amphibious",
    "AttackAbility",
    "CastSpellLegendaryAction",
    "Flyby",
    "Illumination",
    "LegendaryResistance",
    "MagicResistance",
    "MeleeAttack",
    "MeleeOrRangedAttack",
    "MonsterAbility",
    "MonsterCast",
    "Multiattack",
    "NamedAttackAction",
    "NimbleEscape",
    "PackTactics",
    "Pounce",
    "PrimalBond",
    "Rampage",
    "RangedAttack",
    "Regeneration",
    "SavingThrowEffect",
    "SiegeMonster",
    "SpiderClimb",
    "SunlightSensitivity",
    "TinySwarm",
    "WaterBreathing",
    "WebWalker",
    "ability_arguments",
    "builds_its_effects",
    "stated_reach_and_range",
]
