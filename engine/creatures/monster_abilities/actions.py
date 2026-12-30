"""Actions, bonus actions and legendary actions whose stat-block text is fixed
apart from a few values.

`creature_name` is how the text names the monster, lowercase as stat blocks
write it. Multiattack and NamedAttackAction also fit a proper-name monster:
`use_article=False` writes "Garron makes ..." instead of "The Garron makes
...", with the name as it's displayed. Each action's text, and the name of
those with a fixed one, are written by the class (MonsterAbility explains
the pattern)."""

from dataclasses import dataclass, field

from utils.wording import joined
from engine.creatures.monster_abilities.base import MonsterAbility
from engine.creatures.monster_abilities.stat_block_text import listed, subject


@dataclass(kw_only=True, repr=False)
class Rampage(MonsterAbility):
    """A bonus action: "Immediately after dealing damage to a creature that is
    already Bloodied, the X moves up to half its Speed, and it makes one
    <attack_name> attack." The `per_day` every ability takes makes it
    "Rampage (1/Day)"; without it, it's at will. It moves first, then uses
    `attack_name` (its `uses_ability`)."""

    creature_name: str = "creature"
    attack_name: str = "Bite"
    # Written by the class, not passed in:
    name: str = field(init=False)
    description: str = field(init=False)
    uses_ability: str = field(init=False, default="")
    moves_first: bool = field(init=False, default=True)

    def __post_init__(self) -> None:
        self.name = f"Rampage ({self.per_day}/Day)" if self.per_day else "Rampage"
        self.description = (
            "Immediately after dealing damage to a creature that is already"
            f" Bloodied, the {self.creature_name} moves up to half its Speed, and"
            f" it makes one {self.attack_name} attack."
        )
        self.uses_ability = self.attack_name


@dataclass(kw_only=True, repr=False)
class NimbleEscape(MonsterAbility):
    """A bonus action: "The X takes the Disengage or Hide action." """

    creature_name: str = "creature"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Nimble Escape")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} takes the Disengage or Hide action."
        )


@dataclass(kw_only=True, repr=False)
class Multiattack(MonsterAbility):
    """ "The X makes <its attacks>." then `extra_ruling` ("It can replace one
    attack with a Bite attack."). Pass `attacks`, and the text is written from
    them: "two Rend attacks", "one Bite attack and two Claw attacks".
    `attacks_text` is what it says instead, for attacks no AttackSet fits ("two
    Claw attacks and uses Roar"; leave `attacks` out) or worded otherwise ("two
    attacks, using Shortsword and Longbow in any combination").
    Only for a Multiattack that starts "The X makes"; keep one phrased around
    another verb ("The zombie uses Eye Rays twice.") a plain MonsterAbility."""

    creature_name: str = "creature"
    attacks_text: str = ""
    extra_ruling: str = ""
    use_article: bool = True
    # Written by the class, not passed in:
    name: str = field(init=False, default="Multiattack")
    description: str = field(init=False)

    def __post_init__(self) -> None:
        attacks = self.attacks_text or listed(
            tuple(attack_set.text() for attack_set in self.attacks), "and"
        )
        self.description = joined(
            f"{subject(self.creature_name, self.use_article)} makes {attacks}.",
            self.extra_ruling,
        )


@dataclass(kw_only=True, repr=False)
class Pounce(MonsterAbility):
    """A legendary action: "The X moves up to half its Speed, and it makes one
    <attack_name> attack." Unlike Rampage, nothing has to be Bloodied first.
    It moves first, then uses `attack_name` (its `uses_ability`)."""

    creature_name: str = "creature"
    attack_name: str = "Rend"
    # Written by the class, not passed in:
    name: str = field(init=False, default="Pounce")
    description: str = field(init=False)
    uses_ability: str = field(init=False, default="")
    moves_first: bool = field(init=False, default=True)

    def __post_init__(self) -> None:
        self.description = (
            f"{subject(self.creature_name)} moves up to half its Speed, and it"
            f" makes one {self.attack_name} attack."
        )
        self.uses_ability = self.attack_name


@dataclass(kw_only=True, repr=False)
class CastSpellLegendaryAction(MonsterAbility):
    """A legendary action: "The X uses Spellcasting to cast <spell>. The X can't
    take this action again until the start of its next turn." Its `name` is
    passed in."""

    creature_name: str = "creature"
    spell: str = ""
    # Written by the class, not passed in:
    description: str = field(init=False)

    def __post_init__(self) -> None:
        creature = subject(self.creature_name)
        self.description = (
            f"{creature} uses Spellcasting to cast {self.spell}. {creature} can't"
            " take this action again until the start of its next turn."
        )


@dataclass(kw_only=True, repr=False)
class NamedAttackAction(MonsterAbility):
    """An action with its own name ("Chain Lash (Costs 1 Action)") whose whole
    text is "The X makes one <attack_name> attack.", then `extra_ruling`. The
    attack it makes is its `uses_ability`, which the picker fills its row
    from."""

    creature_name: str = "creature"
    attack_name: str = ""
    use_article: bool = True
    extra_ruling: str = ""
    # Written by the class, not passed in:
    description: str = field(init=False)
    uses_ability: str = field(init=False, default="")

    def __post_init__(self) -> None:
        self.description = joined(
            f"{subject(self.creature_name, self.use_article)} makes one"
            f" {self.attack_name} attack.",
            self.extra_ruling,
        )
        self.uses_ability = self.attack_name
