from abc import ABC, abstractmethod

from engine.character.view import CharacterView
from engine.features.feature import Feature, FeatureTrigger
from engine.features.feature_text import Block, Facts


class MetamagicOption(Feature, ABC):
    """One option of the Sorcerer's Metamagic feature. A subclass gives its
    source text in get_description()."""

    def __init__(self, name: str, sorcery_points: int, effect: str):
        self.sorcery_points = sorcery_points
        self.effect = effect
        super().__init__(
            name=name, origin="Metamagic Option", trigger=FeatureTrigger.ON_CAST
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        points = "Point" if self.sorcery_points == 1 else "Points"
        return [
            Facts(
                (
                    ("Cost", f"{self.sorcery_points} Sorcery {points}"),
                    ("Effect", self.effect),
                )
            )
        ]

    @abstractmethod
    def get_description(self, character: CharacterView) -> str:
        pass


class CarefulSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Careful Spell",
            sorcery_points=1,
            effect="Choose up to your Charisma modifier (minimum 1) of the creatures making a save against the spell: they succeed, and take no damage if a success would halve it",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell that forces other creatures to make a saving throw, you can protect some of those creatures from the spell's full force. To do so, spend 1 Sorcery Point and choose a number of those creatures up to your Charisma modifier (minimum of one creature). A chosen creature automatically succeeds on its saving throw against the spell, and it takes no damage if it would normally take half damage on a successful save."


class DistantSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Distant Spell",
            sorcery_points=1,
            effect="Double the range of a spell with a range of at least 5 feet, or make a range of Touch 30 feet",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell that has a range of at least 5 feet, you can spend 1 Sorcery Point to double the spell's range. Or when you cast a spell that has a range of Touch, you can spend 1 Sorcery Point to make the spell's range 30 feet."


class EmpoweredSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Empowered Spell",
            sorcery_points=1,
            effect="Reroll up to your Charisma modifier (minimum 1) of the spell's damage dice; you must use the new rolls. Can be added to another Metamagic option",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you roll damage for a spell, you can spend 1 Sorcery Point to reroll a number of the damage dice up to your Charisma modifier (minimum of one), and you must use the new rolls.\nYou can use Empowered Spell even if you've already used a different Metamagic option during the casting of the spell."


class ExtendedSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Extended Spell",
            sorcery_points=1,
            effect="Double a duration of 1 minute or longer, to a maximum of 24 hours. You have Advantage on saves to maintain Concentration on the spell",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell that has a duration of 1 minute or longer, you can spend 1 Sorcery Point to double its duration to a maximum duration of 24 hours.\nIf the affected spell requires Concentration, you have Advantage on any saving throw you make to maintain that Concentration."


class HeightenedSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Heightened Spell",
            sorcery_points=2,
            effect="One target of the spell has Disadvantage on saves against it",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell that forces a creature to make a saving throw, you can spend 2 Sorcery Points to give one target of the spell Disadvantage on saves against the spell."


class QuickenedSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Quickened Spell",
            sorcery_points=2,
            effect="Cast a spell with a casting time of an action as a Bonus Action. You can't cast another level 1+ spell on the same turn, before or after",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell that has a casting time of an action, you can spend 2 Sorcery Points to change the casting time to a Bonus Action for this casting. You can't modify a spell in this way if you've already cast a level 1+ spell on the current turn, nor can you cast a level 1+ spell on this turn after modifying a spell in this way."


class SeekingSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Seeking Spell",
            sorcery_points=1,
            effect="Reroll the d20 of a spell attack that missed; you must use the new roll. Can be added to another Metamagic option",
        )

    def get_description(self, character: CharacterView) -> str:
        return "If you make an attack roll for a spell and miss, you can spend 1 Sorcery Point to reroll the d20, and you must use the new roll.\nYou can use Seeking Spell even if you've already used a different Metamagic option during the casting of the spell."


class SubtleSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Subtle Spell",
            sorcery_points=1,
            effect="Cast the spell without Verbal, Somatic or Material components, except materials that are consumed or have a listed cost",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell, you can spend 1 Sorcery Point to cast it without any Verbal, Somatic, or Material components, except Material components that are consumed by the spell or that have a cost specified in the spell."


class TransmutedSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Transmuted Spell",
            sorcery_points=1,
            effect="Change the spell's Acid, Cold, Fire, Lightning, Poison or Thunder damage to another type on that list",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell that deals a type of damage from the following list, you can spend 1 Sorcery Point to change that damage type to one of the other listed types: Acid, Cold, Fire, Lightning, Poison, Thunder."


class TwinnedSpell(MetamagicOption):
    def __init__(self):
        super().__init__(
            name="Twinned Spell",
            sorcery_points=1,
            effect="Raise the effective level by 1 of a spell that can target an additional creature with a higher-level slot",
        )

    def get_description(self, character: CharacterView) -> str:
        return "When you cast a spell, such as Charm Person, that can be cast with a higher-level spell slot to target an additional creature, you can spend 1 Sorcery Point to increase the spell's effective level by 1."


# Every Metamagic option: the choices for a MetamagicOption parameter. A new
# one goes here too.
METAMAGIC_OPTIONS: tuple[type[MetamagicOption], ...] = (
    CarefulSpell,
    DistantSpell,
    EmpoweredSpell,
    ExtendedSpell,
    HeightenedSpell,
    QuickenedSpell,
    SeekingSpell,
    SubtleSpell,
    TransmutedSpell,
    TwinnedSpell,
)
