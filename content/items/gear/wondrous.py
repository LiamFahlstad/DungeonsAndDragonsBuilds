from rules.abilities import Ability
from engine.features.improvements import (
    GrantWeaponProficiency,
    AbilityScoreBonus,
    ArmorClassBonus,
    SpeedBonus,
    WeaponDamageBonus,
)
from rules.weapons import WeaponProficiency, WeaponTraits
from engine.items.item import Item, ItemCategory, ItemRarity


class NightVisionGoggles(Item):
    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Nightvision Goggles",
            rarity=ItemRarity.UNCOMMON,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text="While wearing these goggles, you gain darkvision out to 120 feet.",
            is_wearing=is_wearing,
        )


class HobbyHorse(Item):
    def __init__(self):
        super().__init__(
            "Käpphäst",
            rarity=ItemRarity.UNCOMMON,
            category=ItemCategory.WONDROUS,
            slots=2,
            description_text=(
                "A simple hobby horse that transforms into a real mount when brought into a fantasy realm.\n"
                "While mounted, mounting or dismounting the käpphäst costs half your movement.\n"
                "If you take damage while mounted, you must succeed on a Strength or Dexterity saving throw "
                "(your choice). The DC equals the higher of 10 or half the damage taken rounded down. On a failure, you fall "
                "from the mount and are knocked prone."
            ),
        )


class DramaticRainBottle(Item):
    def __init__(self):
        super().__init__(
            "Dramatic Rain in a Bottle",
            rarity=ItemRarity.COMMON,
            category=ItemCategory.WONDROUS,
            slots=2,
            description_text=(
                "Uncorking this bottle summons a personal raincloud that follows you "
                "for 60 minutes, raining gently and dramatically—even indoors. "
                "The rain causes no harm but is perfect for brooding, monologues, or emotional exits. "
                "Purely theatrical."
            ),
        )


class RobeOfLevitation(Item):
    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Robe of Levitation",
            rarity=ItemRarity.COMMON,
            category=ItemCategory.WONDROUS,
            slots=2,
            description_text=(
                "While wearing this robe, you hover 1 foot above the ground at all times. "
                "This provides no mechanical benefit—you cannot cross gaps or avoid terrain. "
                "Your robe billows dramatically as if in constant wind. "
                "You leave faint traces beneath you, and your movement produces a soft windy sound "
                "as loud as footsteps. You always look slightly more epic than others."
            ),
            is_wearing=is_wearing,
        )


class HeartseekersCompass(Item):
    def __init__(self):
        super().__init__(
            "Heartseeker's Compass",
            rarity=ItemRarity.UNCOMMON,
            requires_attunement=True,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "This brass compass does not point north. Instead, it points toward the nearest "
                "creature within 1 mile that it 'likes,' based on emotional resonance such as kindness "
                "or affinity. The criteria are mysterious and determined by the DM."
            ),
        )


class MinorDeathNote(Item):
    def __init__(self):
        super().__init__(
            "Minor Death Note",
            rarity=ItemRarity.COMMON,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "When you write a creature's name in this notebook, that creature immediately receives "
                "a papercut. The effect can only occur once per creature. Harmless, but very annoying."
            ),
        )


class CoinOfTwoFacedJustice(Item):
    def __init__(self):
        super().__init__(
            "Coin of Two-Faced Justice",
            rarity=ItemRarity.UNCOMMON,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "As a bonus action, call and flip this coin. If you call it correctly, you gain advantage "
                "on your next roll; otherwise, you have disadvantage. This effect does not stack and cannot "
                "apply to the coin flip itself."
            ),
        )


class GoldenFrog(Item):
    def __init__(self):
        super().__init__(
            "Golden Frog with a Golden Voice",
            rarity=ItemRarity.RARE,
            category=ItemCategory.WONDROUS,
            slots=2,
            description_text=(
                "This golden frog, once a prince, has a flawless voice and knows every song in the multiverse. "
                "It can perfectly reproduce vocals and instruments. The frog cannot fight, speak normally, "
                "or act outside of music, and may sing randomly unless commanded to remain silent."
            ),
        )


class ButtonOfNobleSacrifice(Item):
    def __init__(self):
        super().__init__(
            "Button of Noble Sacrifice",
            rarity=ItemRarity.LEGENDARY,
            category=ItemCategory.WONDROUS,
            slots=2,
            description_text=(
                "When a creature presses this button, they instantly and irrevocably die. In doing so, "
                "a more pure and deserving creature—fated to die—is spared instead. "
                "The user must know the button's function, but need not believe it. "
                "No one learns who was saved. The user cannot be revived except by Wish or divine intervention."
            ),
        )


class DoomScroll(Item):
    def __init__(self):
        super().__init__(
            "Doom Scroll",
            rarity=ItemRarity.COMMON,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "This scroll displays an endless feed of fascinating but useless information from across the multiverse. "
                "When you read it, you must succeed on a DC 13 Intelligence saving throw or continue reading until the "
                "start of your next turn. Afterward, you have disadvantage on your next Intelligence roll."
            ),
        )


class Kamikaze(Item):
    def __init__(self):
        super().__init__(
            "Kamikaze",
            rarity=ItemRarity.UNCOMMON,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "As an action, you activate this item to immediately cast Fireball centered on yourself. "
                "You automatically fail the saving throw."
            ),
        )


class BadFriendGlasses(Item):
    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "A Bad Friend Glasses",
            rarity=ItemRarity.UNCOMMON,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "While wearing these glasses, you may redirect damage you would take to another player character "
                "with the lowest hit points. You are, objectively, a terrible friend."
            ),
            is_wearing=is_wearing,
        )


class GarbOfLightAndShadow(Item):
    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Garb of Light and Shadow",
            rarity=ItemRarity.COMMON,
            category=ItemCategory.WONDROUS,
            weight=None,
            slots=1,
            description_text="This garb appeals to Fey from one Domain of Delight, such as the Gloaming Court or the Summer Court. While wearing the garb, you have Advantage on ability checks to influence Fey associated with that Domain of Delight.",
            is_wearing=is_wearing,
            is_homebrew=False,
            value=50,
        )


class GenieRobe(Item):
    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Genie Robe",
            rarity=ItemRarity.COMMON,
            category=ItemCategory.WONDROUS,
            weight=None,
            slots=1,
            description_text="This robe appeals to Elementals associated with a particular Elemental Plane (Air, Earth, Fire, Water). While wearing a Genie Robe, you have Advantage on ability checks made to influence Elementals associated with that plane.",
            is_wearing=is_wearing,
            is_homebrew=False,
            value=50,
        )


class CloakOfProtection(Item):
    """A magical cloak that grants +1 AC."""

    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Cloak of Protection",
            rarity=ItemRarity.UNCOMMON,
            requires_attunement=True,
            category=ItemCategory.WONDROUS,
            description_text=(
                "You gain a +1 bonus to AC while wearing this cloak.\n\n"
                "This silken cloak shimmers with protective magic and feels warm to the touch."
            ),
            is_wearing=is_wearing,
            improvements=[ArmorClassBonus(1)],
            is_homebrew=False,
        )


class BracersOfArchery(Item):
    """DMG: proficiency with the Longbow and Shortbow, and +2 damage on ranged
    attacks made with them."""

    _BOWS = (WeaponProficiency.LONGBOW, WeaponProficiency.SHORTBOW)

    @classmethod
    def _is_bow(cls, weapon: WeaponTraits) -> bool:
        # Magic bows subclass Longbow and Shortbow, so they share the kind.
        return weapon.kind in cls._BOWS

    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Bracers of Archery",
            rarity=ItemRarity.UNCOMMON,
            requires_attunement=True,
            category=ItemCategory.WONDROUS,
            description_text=(
                "While wearing these bracers, you have proficiency with the Longbow and "
                "Shortbow, and you gain a +2 bonus to damage rolls on ranged attacks made "
                "with such weapons. (calculated automatically)\n\n"
                "These leather bracers are reinforced with magical sinew, enhancing the wielder's precision."
            ),
            is_wearing=is_wearing,
            is_homebrew=False,
            improvements=[
                GrantWeaponProficiency(
                    [WeaponProficiency.LONGBOW, WeaponProficiency.SHORTBOW]
                ),
                WeaponDamageBonus(self._is_bow, 2, "Bracers of Archery"),
            ],
        )


class GauntletsOfStrength(Item):
    """Magical gauntlets that increase Strength by 2."""

    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Gauntlets of Strength",
            rarity=ItemRarity.RARE,
            requires_attunement=True,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "While wearing these gauntlets, your Strength score increases by 2.\n\n"
                "These steel gauntlets hum with raw, restrained power."
            ),
            is_wearing=is_wearing,
            improvements=[
                AbilityScoreBonus(
                    bonuses=[(Ability.STRENGTH, 2)],
                    total=2,
                    error_prefix="Gauntlets of Strength bonus",
                )
            ],
        )


class CurseEnergyBandage(Item):
    """Bandages infused with curse energy, usable with Unarmed Strikes.
    Each hand holds 1 charge (max 2 total).

    Curse Extraction: as a Bonus Action, extract curse energy from a deceased
    'Accursed' creature to fill one bandage/charge.

    Cursed Strike: when you hit with an Unarmed Strike, expend a charge to deal
    an additional 1d6 Necrotic damage."""

    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Curse-Energy Bandage",
            rarity=ItemRarity.UNCOMMON,
            requires_attunement=True,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "Bandages designed by Celeste and infused with curse energy. "
                "Despite their origin, the bindings should be completely safe to wield, "
                "channeling cursed energy without harming the wearer.\n\n"
                "Each hand can hold 1 charge (max 2 total). "
                "Curse Extraction: As a Bonus Action, extract curse energy from a deceased "
                "'Accursed' creature to fill one bandage/charge.\n"
                "Cursed Strike: When you hit with an Unarmed Strike, you can expend a charge "
                "to deal an additional 1d6 Necrotic damage."
            ),
            is_wearing=is_wearing,
            is_homebrew=True,
        )


class MirinelsBootsOfElvenSpeed(Item):
    """Enchanted boots that grant +5 to speed while worn.
    Crafted with elven magic for swift and silent movement."""

    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "Mirinel's Boots of Elven Speed",
            rarity=ItemRarity.UNCOMMON,
            requires_attunement=True,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "While wearing these enchanted boots, your speed increases by 5 feet.\n\n"
                "These supple leather boots shimmer with elven craftsmanship, "
                "allowing the wearer to move with swift, silent grace."
            ),
            is_wearing=is_wearing,
            improvements=[SpeedBonus(5)],
            is_homebrew=True,
        )


class DurmorsBrokenHeart(Item):
    """A shining, ember-orange ore dropped by the Manifestation of Durmor.
    Once per Long Rest, its holder adds +10 to one ability check."""

    def __init__(self):
        super().__init__(
            "Durmor's Broken Heart",
            rarity=ItemRarity.RARE,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "A shining, beautiful orange ore that glows like a live ember, left behind "
                "when the Manifestation of Durmor fell. It is warm to the touch, and something "
                "deep inside it still beats faintly.\n\n"
                "Heart of the Mountain: When you make an ability check while carrying this ore, "
                "you can add a +10 bonus to the check. Once you use this property, you can't "
                "use it again until you finish a Long Rest."
            ),
            is_homebrew=True,
        )


class TheBurningCape(Item):
    """A cape whose edges burn but never burn out. Once per Long Rest, as a
    Bonus Action, it releases a shower of embers: either reveal invisible and
    hidden things within 30 feet for 1 minute, or end one condition."""

    def __init__(self, is_wearing: bool = True):
        super().__init__(
            "The Burning Cape",
            rarity=ItemRarity.RARE,
            category=ItemCategory.WONDROUS,
            slots=1,
            description_text=(
                "A heavy cape whose edges smoulder with living flame. It burns, but it never "
                "burns out, and it never harms its wearer.\n\n"
                "Shower of Embers: As a Bonus Action, you spread the cape and release a shower "
                "of embers. Choose one of the following effects:\n"
                "1) Reveal: For 1 minute, invisible creatures and objects, hidden markings, "
                "tracks, and concealed passages within 30 feet of you glow with a faint orange light.\n"
                "2) Cleanse: End one condition affecting you or one creature you can see within "
                "30 feet of you.\n"
                "Once you use this property, you can't use it again until you finish a Long Rest."
            ),
            is_wearing=is_wearing,
            is_homebrew=True,
        )
