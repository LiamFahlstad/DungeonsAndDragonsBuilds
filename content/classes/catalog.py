"""Every class and subclass, listed: CLASSES holds each class module's CLASS
and SUBCLASSES each subclass module's SUBCLASS. Adding a class or subclass
means adding its module here.

This is an index of the content/classes package, not a class's module: a
class's own modules still never import its subclasses; only this index
imports both."""

from rules.classes import CharacterClass
from content.classes.class_builder import ClassEntry, SubclassEntry
from content.classes.artificer import artificer
from content.classes.barbarian import barbarian
from content.classes.bard import bard
from content.classes.cleric import cleric
from content.classes.druid import druid
from content.classes.fighter import fighter
from content.classes.monk import monk
from content.classes.paladin import paladin
from content.classes.ranger import ranger
from content.classes.rogue import rogue
from content.classes.sorcerer import sorcerer
from content.classes.warlock import warlock
from content.classes.wizard import wizard
from content.classes.artificer.subclasses import (
    artificer_alchemist,
    artificer_armorer,
    artificer_artillerist,
    artificer_battle_smith,
    artificer_cartographer,
    artificer_reanimator,
)
from content.classes.barbarian.subclasses import (
    barbarian_path_of_the_berserker,
    barbarian_path_of_the_elements,
    barbarian_path_of_the_spiritual_guardian,
    barbarian_path_of_the_wild_heart,
    barbarian_path_of_the_world_tree,
    barbarian_path_of_the_zealot,
)
from content.classes.barbarian.subclasses_2014 import (
    barbarian_path_of_the_ancestral_guardian,
    barbarian_path_of_the_battlerager,
    barbarian_path_of_the_storm_herald,
    barbarian_path_of_wild_magic,
)
from content.classes.bard.subclasses import (
    bard_dance,
    bard_glamour,
    bard_lore,
    bard_moon,
    bard_spirits,
    bard_valor,
)
from content.classes.bard.subclasses_2014 import (
    bard_creation,
    bard_eloquence,
    bard_swords,
    bard_whispers,
)
from content.classes.cleric.subclasses import (
    cleric_arcana,
    cleric_discipline,
    cleric_grave,
    cleric_knowledge,
    cleric_life,
    cleric_light,
    cleric_shadow,
    cleric_trickery,
    cleric_war,
)
from content.classes.cleric.subclasses_2014 import (
    cleric_death,
    cleric_forge,
    cleric_nature,
    cleric_order,
    cleric_peace,
    cleric_tempest,
    cleric_twilight,
)
from content.classes.druid.subclasses import (
    druid_land,
    druid_moon,
    druid_sea,
    druid_stars,
    druid_vermin,
)
from content.classes.druid.subclasses_2014 import (
    druid_dreams,
    druid_shepherd,
    druid_spores,
    druid_wildfire,
)
from content.classes.fighter.subclasses import (
    fighter_arcane_archer,
    fighter_banneret,
    fighter_battle_master,
    fighter_champion,
    fighter_eldritch_knight,
    fighter_psi_warrior,
    fighter_sorrow_knight,
)
from content.classes.fighter.subclasses_2014 import (
    fighter_cavalier,
    fighter_echo_knight,
    fighter_rune_knight,
    fighter_samurai,
)
from content.classes.monk.subclasses import (
    monk_elements,
    monk_mercy,
    monk_mystic_arts,
    monk_mystic_brews,
    monk_open_hand,
    monk_shadow,
)
from content.classes.monk.subclasses_2014 import (
    monk_astral_self,
    monk_drunken_master,
    monk_kensei,
    monk_long_death,
    monk_sun_soul,
)
from content.classes.paladin.subclasses import (
    paladin_ancients,
    paladin_devotion,
    paladin_ebon_blade,
    paladin_genies,
    paladin_glory,
    paladin_holy,
    paladin_vengeance,
)
from content.classes.paladin.subclasses_2014 import (
    paladin_conquest,
    paladin_crown,
    paladin_oathbreaker,
    paladin_redemption,
    paladin_watchers,
)
from content.classes.ranger.subclasses import (
    ranger_beast_master,
    ranger_demon_hunter,
    ranger_fey_wanderer,
    ranger_gloom_stalker,
    ranger_hollow_warden,
    ranger_hunter,
    ranger_winter_walker,
)
from content.classes.ranger.subclasses_2014 import (
    ranger_drakewarden,
    ranger_horizon_walker,
    ranger_monster_slayer,
    ranger_swarmkeeper,
)
from content.classes.rogue.subclasses import (
    rogue_arcane_trickster,
    rogue_assassin,
    rogue_phantom,
    rogue_scion_of_the_three,
    rogue_soul_knife,
    rogue_swashbuckler,
    rogue_thief,
)
from content.classes.rogue.subclasses_2014 import (
    rogue_mastermind,
    rogue_scout,
    rogue_swashbuckler as rogue_swashbuckler_2014,
)
from content.classes.sorcerer.subclasses import (
    sorcerer_aberrant,
    sorcerer_clockwork,
    sorcerer_draconic,
    sorcerer_shadow,
    sorcerer_spellfire,
    sorcerer_wild_magic,
)
from content.classes.sorcerer.subclasses_2014 import (
    sorcerer_divine_soul,
    sorcerer_lunar_sorcery,
    sorcerer_storm_sorcery,
)
from content.classes.warlock.subclasses import (
    warlock_archfey,
    warlock_celestial,
    warlock_fiend,
    warlock_great_old_one,
    warlock_undead,
    warlock_vestige,
)
from content.classes.warlock.subclasses_2014 import (
    warlock_fathomless,
    warlock_hexblade,
    warlock_the_genie,
    warlock_the_undying,
)
from content.classes.wizard.subclasses import (
    wizard_abjurer,
    wizard_bladesinger,
    wizard_conjurer,
    wizard_diviner,
    wizard_enchanter,
    wizard_evoker,
    wizard_illusionist,
    wizard_necromancer,
    wizard_transmuter,
)
from content.classes.wizard.subclasses_2014 import (
    wizard_chronurgy,
    wizard_graviturgy,
    wizard_order_of_scribes,
)

CLASSES: tuple[ClassEntry, ...] = (
    artificer.CLASS,
    barbarian.CLASS,
    bard.CLASS,
    cleric.CLASS,
    druid.CLASS,
    fighter.CLASS,
    monk.CLASS,
    paladin.CLASS,
    ranger.CLASS,
    rogue.CLASS,
    sorcerer.CLASS,
    warlock.CLASS,
    wizard.CLASS,
)

SUBCLASSES: tuple[SubclassEntry, ...] = (
    artificer_alchemist.SUBCLASS,
    artificer_armorer.SUBCLASS,
    artificer_artillerist.SUBCLASS,
    artificer_battle_smith.SUBCLASS,
    artificer_cartographer.SUBCLASS,
    artificer_reanimator.SUBCLASS,
    barbarian_path_of_the_berserker.SUBCLASS,
    barbarian_path_of_the_elements.SUBCLASS,
    barbarian_path_of_the_spiritual_guardian.SUBCLASS,
    barbarian_path_of_the_wild_heart.SUBCLASS,
    barbarian_path_of_the_world_tree.SUBCLASS,
    barbarian_path_of_the_zealot.SUBCLASS,
    barbarian_path_of_the_ancestral_guardian.SUBCLASS,
    barbarian_path_of_the_battlerager.SUBCLASS,
    barbarian_path_of_the_storm_herald.SUBCLASS,
    barbarian_path_of_wild_magic.SUBCLASS,
    bard_dance.SUBCLASS,
    bard_glamour.SUBCLASS,
    bard_lore.SUBCLASS,
    bard_moon.SUBCLASS,
    bard_spirits.SUBCLASS,
    bard_valor.SUBCLASS,
    bard_creation.SUBCLASS,
    bard_eloquence.SUBCLASS,
    bard_swords.SUBCLASS,
    bard_whispers.SUBCLASS,
    cleric_arcana.SUBCLASS,
    cleric_discipline.SUBCLASS,
    cleric_grave.SUBCLASS,
    cleric_knowledge.SUBCLASS,
    cleric_life.SUBCLASS,
    cleric_light.SUBCLASS,
    cleric_shadow.SUBCLASS,
    cleric_trickery.SUBCLASS,
    cleric_war.SUBCLASS,
    cleric_death.SUBCLASS,
    cleric_forge.SUBCLASS,
    cleric_nature.SUBCLASS,
    cleric_order.SUBCLASS,
    cleric_peace.SUBCLASS,
    cleric_tempest.SUBCLASS,
    cleric_twilight.SUBCLASS,
    druid_land.SUBCLASS,
    druid_moon.SUBCLASS,
    druid_sea.SUBCLASS,
    druid_stars.SUBCLASS,
    druid_vermin.SUBCLASS,
    druid_dreams.SUBCLASS,
    druid_shepherd.SUBCLASS,
    druid_spores.SUBCLASS,
    druid_wildfire.SUBCLASS,
    fighter_arcane_archer.SUBCLASS,
    fighter_banneret.SUBCLASS,
    fighter_battle_master.SUBCLASS,
    fighter_champion.SUBCLASS,
    fighter_eldritch_knight.SUBCLASS,
    fighter_psi_warrior.SUBCLASS,
    fighter_sorrow_knight.SUBCLASS,
    fighter_cavalier.SUBCLASS,
    fighter_echo_knight.SUBCLASS,
    fighter_rune_knight.SUBCLASS,
    fighter_samurai.SUBCLASS,
    monk_elements.SUBCLASS,
    monk_mercy.SUBCLASS,
    monk_mystic_arts.SUBCLASS,
    monk_mystic_brews.SUBCLASS,
    monk_open_hand.SUBCLASS,
    monk_shadow.SUBCLASS,
    monk_astral_self.SUBCLASS,
    monk_drunken_master.SUBCLASS,
    monk_kensei.SUBCLASS,
    monk_long_death.SUBCLASS,
    monk_sun_soul.SUBCLASS,
    paladin_ancients.SUBCLASS,
    paladin_devotion.SUBCLASS,
    paladin_ebon_blade.SUBCLASS,
    paladin_genies.SUBCLASS,
    paladin_glory.SUBCLASS,
    paladin_holy.SUBCLASS,
    paladin_vengeance.SUBCLASS,
    paladin_conquest.SUBCLASS,
    paladin_crown.SUBCLASS,
    paladin_oathbreaker.SUBCLASS,
    paladin_redemption.SUBCLASS,
    paladin_watchers.SUBCLASS,
    ranger_beast_master.SUBCLASS,
    ranger_demon_hunter.SUBCLASS,
    ranger_fey_wanderer.SUBCLASS,
    ranger_gloom_stalker.SUBCLASS,
    ranger_hollow_warden.SUBCLASS,
    ranger_hunter.SUBCLASS,
    ranger_winter_walker.SUBCLASS,
    ranger_drakewarden.SUBCLASS,
    ranger_horizon_walker.SUBCLASS,
    ranger_monster_slayer.SUBCLASS,
    ranger_swarmkeeper.SUBCLASS,
    rogue_arcane_trickster.SUBCLASS,
    rogue_assassin.SUBCLASS,
    rogue_phantom.SUBCLASS,
    rogue_scion_of_the_three.SUBCLASS,
    rogue_soul_knife.SUBCLASS,
    rogue_swashbuckler.SUBCLASS,
    rogue_thief.SUBCLASS,
    rogue_mastermind.SUBCLASS,
    rogue_scout.SUBCLASS,
    rogue_swashbuckler_2014.SUBCLASS,
    sorcerer_aberrant.SUBCLASS,
    sorcerer_clockwork.SUBCLASS,
    sorcerer_draconic.SUBCLASS,
    sorcerer_shadow.SUBCLASS,
    sorcerer_spellfire.SUBCLASS,
    sorcerer_wild_magic.SUBCLASS,
    sorcerer_divine_soul.SUBCLASS,
    sorcerer_lunar_sorcery.SUBCLASS,
    sorcerer_storm_sorcery.SUBCLASS,
    warlock_archfey.SUBCLASS,
    warlock_celestial.SUBCLASS,
    warlock_fiend.SUBCLASS,
    warlock_great_old_one.SUBCLASS,
    warlock_undead.SUBCLASS,
    warlock_vestige.SUBCLASS,
    warlock_fathomless.SUBCLASS,
    warlock_hexblade.SUBCLASS,
    warlock_the_genie.SUBCLASS,
    warlock_the_undying.SUBCLASS,
    wizard_abjurer.SUBCLASS,
    wizard_bladesinger.SUBCLASS,
    wizard_conjurer.SUBCLASS,
    wizard_diviner.SUBCLASS,
    wizard_enchanter.SUBCLASS,
    wizard_evoker.SUBCLASS,
    wizard_illusionist.SUBCLASS,
    wizard_necromancer.SUBCLASS,
    wizard_transmuter.SUBCLASS,
    wizard_chronurgy.SUBCLASS,
    wizard_graviturgy.SUBCLASS,
    wizard_order_of_scribes.SUBCLASS,
)


def class_entry(character_class: CharacterClass) -> ClassEntry:
    """The entry of `character_class`."""
    for entry in CLASSES:
        if entry.character_class is character_class:
            return entry
    raise KeyError(f"{character_class} has no entry in CLASSES")


def subclasses_of(character_class: CharacterClass) -> tuple[SubclassEntry, ...]:
    """The entries of `character_class`'s subclasses, in SUBCLASSES order."""
    return tuple(
        entry for entry in SUBCLASSES if entry.character_class is character_class
    )
