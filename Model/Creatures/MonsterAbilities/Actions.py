"""Actions, bonus actions and legendary actions with a fixed stat-block text."""

from typing import Optional, Unpack

from Model.Creatures.MonsterAbilities.Base import AbilityOptions, MonsterAbility


class Rampage(MonsterAbility):
    """A bonus action for the standard Rampage text (a free move + extra
    attack after bloodying a creature). The `per_day` every ability takes
    names a limited variant (`1` -> "Rampage (1/Day)"); without it, it's at
    will."""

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
            f"Immediately after dealing damage to a creature that is "
            f"already Bloodied, the {creature_name} moves up to half "
            f"its Speed, and it makes one {attack_name} attack.",
            **options,
        )


class NimbleEscape(MonsterAbility):
    """A bonus action for the standard Nimble Escape text (Disengage or
    Hide as a bonus action)."""

    def __init__(
        self, *, creature_name: str = "creature", **options: Unpack[AbilityOptions]
    ):
        self.creature_name = creature_name
        super().__init__(
            "Nimble Escape",
            f"The {creature_name} takes the Disengage or Hide action.",
            **options,
        )


class Multiattack(MonsterAbility):
    """An action for the standard Multiattack text. `attacks_text` is the
    free-text clause that follows "The <creature> makes " (e.g. "two Rend
    attacks" or "two attacks, using Scimitar and Pistol in any
    combination"); the wide variety of real stat-block phrasing here doesn't
    template further without becoming lossy. `extra_ruling` covers a
    trailing rider sentence like "It can replace one attack with a Bite
    attack." Only fits monsters whose Multiattack sentence actually starts
    with "The <creature> makes ..." -- ones phrased around a different verb
    (e.g. "The zombie uses Eye Rays twice.") should stay a plain
    MonsterAbility instead of being forced into this shape. Set
    `use_article=False` for a proper-name monster whose stat block omits
    "The" (e.g. "Garron makes two Surgeon's Maul attacks." rather than
    "The Garron makes...") -- pass the exact display name as `creature_name`
    in that case."""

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
        article = "The " if use_article else ""
        ruling = f" {extra_ruling}" if extra_ruling else ""
        super().__init__(
            "Multiattack",
            f"{article}{creature_name} makes {attacks_text}.{ruling}",
            **options,
        )


class Pounce(MonsterAbility):
    """A legendary action for the standard Pounce text (a free half-Speed
    move plus one attack, with no Bloodied trigger -- unlike Rampage).
    `attack_name` defaults to "Rend", matching every stat block that uses
    this trait in the current corpus."""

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
            f"The {creature_name} moves up to half its Speed, and it "
            f"makes one {attack_name} attack.",
            **options,
        )


class CastSpellLegendaryAction(MonsterAbility):
    """A legendary action for the standard "uses Spellcasting to cast X"
    idiom, with the fixed "can't take this action again until the start of
    its next turn" recharge rider."""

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
            f"The {creature_name} uses Spellcasting to cast {spell}. "
            f"The {creature_name} can't take this action again until "
            f"the start of its next turn.",
            **options,
        )


class NamedAttackAction(MonsterAbility):
    """An action for the "makes one X attack" idiom under a bespoke action
    name -- unlike Multiattack, whose name is always literally
    "Multiattack", this covers a legendary/bonus action with its own name
    (e.g. "Chain Lash (Costs 1 Action)") whose entire body is "The bell
    saint makes one Chain Lash attack." `use_article` mirrors Multiattack's
    for proper-name monsters that don't take "The" (pass the exact display
    name as `creature_name` in that case). The attack it makes is its
    `uses_ability`, which the picker fills its row from."""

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
        article = "The " if use_article else ""
        ruling = f" {extra_ruling}" if extra_ruling else ""
        super().__init__(
            name,
            f"{article}{creature_name} makes one {attack_name} attack.{ruling}",
            uses_ability=attack_name,
            # A caller's uses_ability is a TypeError here (derived_options).
            **options,  # pyright: ignore[reportCallIssue]
        )
