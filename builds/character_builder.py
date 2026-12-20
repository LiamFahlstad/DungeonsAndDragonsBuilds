from typing import Callable, Optional, TypeGuard

from character_content.classes.base_classes.class_builder import (
    AppliedLevelFeatures,
    MulticlassBuilder,
    StarterClassBuilder,
)
from model.character import Character
from model.character_sources import CharacterSources
import builds.examples
from builds.starting_equipment import set_starting_equipment
from model.inventory import Bought, Inventory
from character_content.items import (
    armor as armor_types,
    items as item_types,
    weapons as weapon_types,
)
from character_content.species.species_builder import SpeciesBuilder


class CharacterBuilder:
    def __init__(
        self,
        name: str,
        starter_class_builder: StarterClassBuilder,
        species_builder: SpeciesBuilder,
        multiclass_builders: Optional[list[MulticlassBuilder]] = None,
    ):
        self.name = name
        self.starter_class_builder = starter_class_builder
        self.species_builder = species_builder
        self.multiclass_builders = multiclass_builders or []
        self.inventory = Inventory()
        set_starting_equipment(
            self.inventory,
            base_class=starter_class_builder.base_class,
            default_equipment=starter_class_builder.non_generic_arguments.default_equipment,
            add_default_equipment=starter_class_builder.add_default_equipment,
            default_pack=starter_class_builder.non_generic_arguments.default_pack,
            armor=starter_class_builder.armor,
            weapons=starter_class_builder.weapons,
            items=starter_class_builder.items,
        )

    def add_adventuring_gear(
        self,
        label: str,
        armor: Optional[list[armor_types.AbstractArmor | Bought]] = None,
        weapons: Optional[list[weapon_types.AbstractWeapon | Bought]] = None,
        items: Optional[list[tuple[item_types.Item | Bought, int]]] = None,
        gold: float = 0,
    ) -> "CharacterBuilder":
        """Record gear earned after character creation (loot, purchases, ...)
        as its own labeled entry on the sheet, separate from Starting
        Equipment. Call as many times as needed, e.g. once per adventure.
        Items are found by default; wrap one in Bought(item) - or
        Bought(item, price=X) to override the amount paid - to mark it as
        purchased instead. Pass gold=X for a net GP change from this entry
        that isn't tied to a specific item (loot found, a cost paid) -
        positive gains, negative spends."""
        self.inventory.add_adventuring_gear(
            label, armor=armor, weapons=weapons, items=items, gold=gold
        )
        return self

    def drop_item(
        self,
        item: (
            armor_types.AbstractArmor
            | weapon_types.AbstractWeapon
            | item_types.Item
            | type
        ),
    ) -> "CharacterBuilder":
        """Mark a previously-added item (starting gear or adventuring gear)
        as no longer carried: it stops applying mechanically and disappears
        from the sheet, while the code that added it stays in the build as a
        record of what the character used to have. Pass the exact object
        reference it was added with, or its class (e.g. weapon_types.Dagger) to
        look it up by type - only works when exactly one instance of that
        class was added anywhere; get_starting_item() gives you an
        unambiguous reference to something from Starting Equipment
        specifically, or otherwise pass the specific instance instead."""
        self.inventory.drop_item(item)
        return self

    def consume_item(self, item_type: type, quantity: int = 1) -> "CharacterBuilder":
        """Reduce a stackable item's quantity (use 1 of 5 potions, fire 3 of
        20 arrows) instead of dropping the whole stack. See
        Inventory.consume_item()."""
        self.inventory.consume_item(item_type, quantity)
        return self

    def get_starting_item(
        self, item_type: type
    ) -> armor_types.AbstractArmor | weapon_types.AbstractWeapon | item_types.Item:
        """Look up a single Starting Equipment item by class, e.g. to
        drop_item() it later even after adventuring gear adds more of the
        same type. Stays unambiguous no matter what's added afterward, since
        it only ever looks at Starting Equipment."""
        return self.inventory.get_starting_item(item_type)

    def build(self) -> Character:
        # Every builder (starting class, multiclasses, species) grants
        # into these one set of sources; the Character is made from them
        # at the end.
        sources = CharacterSources()
        applied_level_features = AppliedLevelFeatures()

        sources = self.starter_class_builder.create(sources, applied_level_features)

        for multiclass_builder in self.multiclass_builders:
            sources = multiclass_builder.create(sources, applied_level_features)

        abilities = sources.base_abilities
        if abilities is None:
            raise ValueError("AbilityScores is None.")
        ability_with_highest_modifier = (
            abilities.get_spell_casting_ability_with_highest_modifier()
        )
        # A spellcasting class states its own ability (Paladin: Charisma, ...);
        # only a character with no class spellcasting falls back to their best
        # mental score (e.g. for species/feat spells).
        if sources.spell_casting_ability is None:
            sources.spell_casting_ability = ability_with_highest_modifier

        self.species_builder.build(sources, ability_with_highest_modifier)

        sources.character_name = self.name
        sources.is_example = type(self).__module__.startswith(
            f"{builds.examples.__name__}."
        )

        # Equipment: starting gear plus everything since added/dropped via
        # self.inventory. A copy, so gear added to or dropped from either one
        # later never changes the other. (Weapon proficiency is worked out on
        # read, so the order this happens in doesn't matter.)
        sources.inventory = self.inventory.copy()

        return Character(sources)


# A build file's class: it takes no arguments, since it hands CharacterBuilder
# its own name, class builders and species builder. Call it for a fresh build.
BuildClass = Callable[[], CharacterBuilder]


def is_build_class(value: object, module_name: str) -> TypeGuard[BuildClass]:
    """Whether `value` is a build class defined in the module `module_name` (not
    CharacterBuilder itself, nor one a build file imports)."""
    return (
        isinstance(value, type)
        and issubclass(value, CharacterBuilder)
        and value is not CharacterBuilder
        and value.__module__ == module_name
    )
