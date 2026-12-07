"""Actions, bonus actions and legendary actions whose stat-block text is fixed
apart from a few values.

`creature_name` is how the text names the monster, lowercase as stat blocks
write it. Multiattack and NamedAttackAction also fit a proper-name monster:
`use_article=False` writes "Garron makes ..." instead of "The Garron makes
...", with the name as it's displayed."""

from typing import Unpack

from Model.Creatures.MonsterAbilities.Base import AbilityOptions, MonsterAbility
from Model.Creatures.MonsterAbilities.StatBlockText import subject, then


class Rampage(MonsterAbility):
    """A bonus action: "Immediately after dealing damage to a creature that is
    already Bloodied, the X moves up to half its Speed, and it makes one
    <attack_name> attack." The `per_day` every ability takes makes it
    "Rampage (1/Day)"; without it, it's at will. It moves first, then uses
    `attack_name` (its `uses_ability`)."""

    derived_options = frozenset({"uses_ability", "moves_first"})

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        attack_name: str = "Bite",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attack_name = attack_name
        per_day = options.get("per_day")
        super().__init__(
            f"Rampage ({per_day}/Day)" if per_day else "Rampage",
            "Immediately after dealing damage to a creature that is already"
            f" Bloodied, the {creature_name} moves up to half its Speed, and it"
            f" makes one {attack_name} attack.",
            uses_ability=attack_name,
            moves_first=True,
            # A caller's uses_ability or moves_first is a TypeError here.
            **options,  # pyright: ignore[reportCallIssue]
        )


class NimbleEscape(MonsterAbility):
    """A bonus action: "The X takes the Disengage or Hide action." """

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Nimble Escape",
            f"{subject(creature_name)} takes the Disengage or Hide action.",
            **options,
        )


class Multiattack(MonsterAbility):
    """ "The X makes <attacks_text>." then `extra_ruling` ("It can replace one
    attack with a Bite attack."). `attacks_text` is free text ("two Rend
    attacks", "two attacks, using Scimitar and Pistol in any combination").
    Only for a Multiattack that starts "The X makes"; keep one phrased around
    another verb ("The zombie uses Eye Rays twice.") a plain MonsterAbility."""

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        attacks_text: str = "",
        extra_ruling: str = "",
        use_article: bool = True,
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attacks_text = attacks_text
        self.extra_ruling = extra_ruling
        self.use_article = use_article
        super().__init__(
            "Multiattack",
            f"{subject(creature_name, use_article)} makes {attacks_text}."
            f"{then(extra_ruling)}",
            **options,
        )


class Pounce(MonsterAbility):
    """A legendary action: "The X moves up to half its Speed, and it makes one
    <attack_name> attack." Unlike Rampage, nothing has to be Bloodied first.
    It moves first, then uses `attack_name` (its `uses_ability`)."""

    derived_options = frozenset({"uses_ability", "moves_first"})

    def __init__(
        self,
        *,
        creature_name: str = "creature",
        attack_name: str = "Rend",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attack_name = attack_name
        super().__init__(
            "Pounce",
            f"{subject(creature_name)} moves up to half its Speed, and it makes"
            f" one {attack_name} attack.",
            uses_ability=attack_name,
            moves_first=True,
            # A caller's uses_ability or moves_first is a TypeError here.
            **options,  # pyright: ignore[reportCallIssue]
        )


class CastSpellLegendaryAction(MonsterAbility):
    """A legendary action: "The X uses Spellcasting to cast <spell>. The X can't
    take this action again until the start of its next turn." """

    def __init__(
        self,
        *,
        name: str,
        creature_name: str = "creature",
        spell: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.spell = spell
        super().__init__(
            name,
            f"{subject(creature_name)} uses Spellcasting to cast {spell}."
            f" {subject(creature_name)} can't take this action again until the"
            " start of its next turn.",
            **options,
        )


class NamedAttackAction(MonsterAbility):
    """An action with its own name ("Chain Lash (Costs 1 Action)") whose whole
    text is "The X makes one <attack_name> attack.", then `extra_ruling`. The
    attack it makes is its `uses_ability`, which the picker fills its row
    from."""

    derived_options = frozenset({"uses_ability"})

    def __init__(
        self,
        *,
        name: str,
        creature_name: str = "creature",
        attack_name: str = "",
        use_article: bool = True,
        extra_ruling: str = "",
        **options: Unpack[AbilityOptions],
    ):
        self.creature_name = creature_name
        self.attack_name = attack_name
        self.use_article = use_article
        self.extra_ruling = extra_ruling
        super().__init__(
            name,
            f"{subject(creature_name, use_article)} makes one {attack_name}"
            f" attack.{then(extra_ruling)}",
            uses_ability=attack_name,
            # A caller's uses_ability is a TypeError here (derived_options).
            **options,  # pyright: ignore[reportCallIssue]
        )
