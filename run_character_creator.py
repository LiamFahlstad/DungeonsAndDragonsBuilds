import argparse
import importlib
import inspect
import pathlib
import pkgutil
import shutil

import builds.examples as examples_package
import core.definitions as Definitions
from builds.character_builder import BuildClass, CharacterBuilder, is_build_class
from builds.characters import (
    y2024_artificer_battle_smith_petra_gearhollow,
    y2024_artificer_cartographer_obmar_stalskagg,
    y2024_artificer_reanimator_dessie,
    y2024_barbarian_berserker_ymira_skullcrusher,
    y2024_barbarian_world_tree_dagny_evergrasp,
    y2024_bard_glamour_iselle_moonweave,
    y2024_bard_glamour_thomas,
    y2024_bard_lore_tobias_greyquill,
    y2024_bard_swords_thomas,
    y2024_bard_valor_clover,
    y2024_bard_valor_thomas,
    y2024_cleric_knowledge_thaddeus_loreweaver,
    y2024_cleric_light_gabriel_greybeard,
    y2024_cleric_light_solenne_brightward,
    y2024_cleric_light_astrid,
    y2024_druid_moon_maggie,
    y2024_druid_moon_ursaline_nightpelt,
    y2024_fighter_battle_master_reynard_steelvow,
    y2024_fighter_battle_master_erik,
    y2024_fighter_champion_osric_ironheart,
    y2024_fighter_champion_talia_swiftguard,
    y2024_monk_elements_kivi_jatti,
    y2024_monk_elements_krag_stormfist,
    y2024_monk_shadow_umbra_silentfang,
    y2024_paladin_devotion_edmund,
    y2024_paladin_devotion_elric_pactsworn,
    y2024_paladin_glory_balder_sunoath,
    y2024_paladin_vengeance_nadia_ironvow,
    y2024_ranger_beast_master_orin_packleader,
    y2024_ranger_drakewarden_hanna,
    y2024_ranger_gloom_stalker_nyx_shadowtracker,
    y2024_ranger_winter_walker_saga,
    y2024_rogue_arcane_trickster_thum_schtock,
    y2024_rogue_assassin_lysandra_nightblade,
    y2024_rogue_shadow_monk_kagen_voidstep,
    y2024_rogue_thief_linnea,
    y2024_sorcerer_draconic_ignatia_emberscale,
    y2024_sorcerer_clockwork_olle,
    y2024_warlock_archfey_caelum_bladefey,
    y2024_warlock_archfey_wrenna_thornpact,
    y2024_wizard_bladesinger_ilyana_bladesong,
    y2024_wizard_divination_percival_farsight,
)
from builds.test_characters import (
    spell_slot_test_paladin4_wizard3,
    spell_slot_test_paladin5,
    spell_slot_test_wizard3_warlock3,
    spell_slot_test_wizard5,
)
from presentation.character_sheet_writers import (
    HtmlCharacterSheetWriter,
    get_output_folder,
)


class BuildSelector:
    @staticmethod
    def builds() -> dict[str, BuildClass]:
        return {
            "Y2024_Artificer_BattleSmith_PetraGearhollow": y2024_artificer_battle_smith_petra_gearhollow.Y2024ArtificerBattleSmithPetraGearhollowCharacterBuilder,
            "Y2024_Artificer_Cartographer_ObmarStalskagg": y2024_artificer_cartographer_obmar_stalskagg.Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
            "Y2024_Artificer_Reanimator_Dessie": y2024_artificer_reanimator_dessie.Y2024ArtificerReanimatorDessieCharacterBuilder,
            "Y2024_Barbarian_Berserker_YmiraSkullcrusher": y2024_barbarian_berserker_ymira_skullcrusher.Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder,
            "Y2024_Barbarian_WorldTree_DagnyEvergrasp": y2024_barbarian_world_tree_dagny_evergrasp.Y2024BarbarianWorldTreeDagnyEvergraspCharacterBuilder,
            "Y2024_Bard_Glamour_IselleMoonweave": y2024_bard_glamour_iselle_moonweave.Y2024BardGlamourIselleMoonweaveCharacterBuilder,
            "Y2024_Bard_Glamour_Thomas": y2024_bard_glamour_thomas.Y2024BardGlamourThomasCharacterBuilder,
            "Y2024_Bard_Lore_TobiasGreyquill": y2024_bard_lore_tobias_greyquill.Y2024BardLoreTobiasGreyquillCharacterBuilder,
            "Y2024_Bard_Swords_Thomas": y2024_bard_swords_thomas.Y2024BardSwordsThomasCharacterBuilder,
            "Y2024_Bard_Valor_Clover": y2024_bard_valor_clover.Y2024BardValorCloverCharacterBuilder,
            "Y2024_Bard_Valor_Thomas": y2024_bard_valor_thomas.Y2024BardValorThomasCharacterBuilder,
            "Y2024_Cleric_Knowledge_ThaddeusLoreweaver": y2024_cleric_knowledge_thaddeus_loreweaver.Y2024ClericKnowledgeThaddeusLoreweaverCharacterBuilder,
            "Y2024_Cleric_Light_SolenneBrightward": y2024_cleric_light_solenne_brightward.Y2024ClericLightSolenneBrightwardCharacterBuilder,
            "Y2024_Cleric_Light_GabrielGreybeard": y2024_cleric_light_gabriel_greybeard.Y2024ClericLightGabrielGreybeardCharacterBuilder,
            "Y2024_Druid_Moon_Maggie": y2024_druid_moon_maggie.Y2024DruidMoonMaggieCharacterBuilder,
            "Y2024_Druid_Moon_UrsalineNightpelt": y2024_druid_moon_ursaline_nightpelt.Y2024DruidMoonUrsalineNightpeltCharacterBuilder,
            "Y2024_Monk_Elements_KragStormfist": y2024_monk_elements_krag_stormfist.Y2024MonkElementsKragStormfistCharacterBuilder,
            "Y2024_Fighter_BattleMaster_ReynardSteelvow": y2024_fighter_battle_master_reynard_steelvow.Y2024FighterBattleMasterReynardSteelvowCharacterBuilder,
            "Y2024_Fighter_Champion_OsricIronheart": y2024_fighter_champion_osric_ironheart.Y2024FighterChampionOsricIronheartCharacterBuilder,
            "Y2024_Fighter_Champion_TaliaSwiftguard": y2024_fighter_champion_talia_swiftguard.Y2024FighterChampionTaliaSwiftguardCharacterBuilder,
            "Y2024_Monk_Shadow_UmbraSilentfang": y2024_monk_shadow_umbra_silentfang.Y2024MonkShadowUmbraSilentfangCharacterBuilder,
            "Y2024_Monk_Elements_KiviJatti": y2024_monk_elements_kivi_jatti.Y2024MonkElementsKiviJattiCharacterBuilder,
            "Y2024_Paladin_Glory_BalderSunoath": y2024_paladin_glory_balder_sunoath.Y2024PaladinGloryBalderSunoathCharacterBuilder,
            "Y2024_Paladin_Vengeance_NadiaIronvow": y2024_paladin_vengeance_nadia_ironvow.Y2024PaladinVengeanceNadiaIronvowCharacterBuilder,
            "Y2024_Paladin_Devotion_ElricPactsworn": y2024_paladin_devotion_elric_pactsworn.Y2024PaladinDevotionElricPactswornCharacterBuilder,
            "Y2024_Paladin_Devotion_Edmund": y2024_paladin_devotion_edmund.Y2024PaladinDevotionEdmundCharacterBuilder,
            "Y2024_Ranger_BeastMaster_OrinPackleader": y2024_ranger_beast_master_orin_packleader.Y2024RangerBeastMasterOrinPackleaderCharacterBuilder,
            "Y2024_Ranger_Drakewarden_Hanna": y2024_ranger_drakewarden_hanna.Y2024RangerDrakewardenHannaCharacterBuilder,
            "Y2024_Ranger_GloomStalker_NyxShadowtracker": y2024_ranger_gloom_stalker_nyx_shadowtracker.Y2024RangerGloomStalkerNyxShadowtrackerCharacterBuilder,
            "Y2024_Rogue_ArcaneTrickster_ThumSchtock": y2024_rogue_arcane_trickster_thum_schtock.Y2024RogueArcaneTricksterThumSchtockCharacterBuilder,
            "Y2024_Rogue_Assassin_LysandraNightblade": y2024_rogue_assassin_lysandra_nightblade.Y2024RogueAssassinLysandraNightbladeCharacterBuilder,
            "Y2024_Rogue_ShadowMonk_KagenVoidstep": y2024_rogue_shadow_monk_kagen_voidstep.Y2024RogueShadowMonkKagenVoidstepCharacterBuilder,
            "Y2024_Sorcerer_Draconic_IgnatiaEmberscale": y2024_sorcerer_draconic_ignatia_emberscale.Y2024SorcererDraconicIgnatiaEmberscaleCharacterBuilder,
            "Y2024_Warlock_Archfey_WrennaThornpact": y2024_warlock_archfey_wrenna_thornpact.Y2024WarlockArchfeyWrennaThornpactCharacterBuilder,
            "Y2024_Warlock_Archfey_CaelumBladefey": y2024_warlock_archfey_caelum_bladefey.Y2024WarlockArchfeyCaelumBladefeyCharacterBuilder,
            "Y2024_Wizard_Bladesinger_IlyanaBladesong": y2024_wizard_bladesinger_ilyana_bladesong.Y2024WizardBladesingerIlyanaBladesongCharacterBuilder,
            "Y2024_Wizard_Divination_PercivalFarsight": y2024_wizard_divination_percival_farsight.Y2024WizardDivinationPercivalFarsightCharacterBuilder,
            "Y2024_Fighter_BattleMaster_Erik": y2024_fighter_battle_master_erik.Y2024FighterBattleMasterErikCharacterBuilder,
            "Y2024_Cleric_Light_Astrid": y2024_cleric_light_astrid.Y2024ClericLightAstridCharacterBuilder,
            "Y2024_Rogue_Thief_Linnea": y2024_rogue_thief_linnea.Y2024RogueThiefLinneaCharacterBuilder,
            "Y2024_Ranger_WinterWalker_Saga": y2024_ranger_winter_walker_saga.Y2024RangerWinterWalkerSagaCharacterBuilder,
            "Y2024_Sorcerer_Clockwork_Olle": y2024_sorcerer_clockwork_olle.Y2024SorcererClockworkOlleCharacterBuilder,
            "SpellSlotTestWizard5": spell_slot_test_wizard5.SpellSlotTestWizard5CharacterBuilder,
            "SpellSlotTestPaladin5": spell_slot_test_paladin5.SpellSlotTestPaladin5CharacterBuilder,
            "SpellSlotTestPaladin4Wizard3": spell_slot_test_paladin4_wizard3.SpellSlotTestPaladin4Wizard3CharacterBuilder,
            "SpellSlotTestWizard3Warlock3": spell_slot_test_wizard3_warlock3.SpellSlotTestWizard3Warlock3CharacterBuilder,
        }

    @staticmethod
    def get_build(build_name: str) -> CharacterBuilder:
        """A fresh build of the registered `build_name`."""
        return BuildSelector.builds()[build_name]()


class ExampleSelector:
    @staticmethod
    def builds() -> dict[str, BuildClass]:
        example_builds: dict[str, BuildClass] = {}
        for module_info in pkgutil.iter_modules(
            examples_package.__path__, prefix=f"{examples_package.__name__}."
        ):
            if module_info.name.rpartition(".")[2].startswith("_"):
                continue
            module = importlib.import_module(module_info.name)
            for attr_name, attr_value in inspect.getmembers(module, inspect.isclass):
                if is_build_class(attr_value, module.__name__):
                    example_builds[attr_name] = attr_value
        return example_builds


def remove_stale_character_folders(
    written_folders: set[pathlib.Path], examples: bool
) -> None:
    """Delete the character-sheet folders in Output/ this run owns but didn't
    write - left behind by a build that was deleted or renamed. A plain run
    owns the non-example folders, an --example run the `example_` ones;
    folders without a character.html (BuildGroups, ItemSheets, ...) and the
    blank template are never touched."""
    for folder in pathlib.Path("Output").iterdir():
        if folder.name == "_blank_template" or folder in written_folders:
            continue
        if folder.name.startswith("example_") != examples:
            continue
        if not (folder / "character.html").is_file():
            continue
        print(f"Removing stale character sheet folder: {folder}")
        shutil.rmtree(folder)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--example",
        action="store_true",
        help="Create character sheets for all example builds in builds/examples instead "
        "of the default builds in run_character_creator.py.",
    )
    parser.add_argument(
        "--feature-tags",
        action="store_true",
        help="Show the tag chips beside each feature's name (action economy, "
        "duration, range, save DC and usage roles such as Damage or Heal), and "
        "the usage-role chips on spells. Off by default; the Passive, "
        "Concentration and Ritual tags are always shown.",
    )
    parser.add_argument(
        "--source-text",
        action="store_true",
        help="Print each feature's and spell's source rules text instead of "
        "its improved description (a clearer layout of the same rules that "
        "some features and spells have).",
    )
    parser.add_argument(
        "--probability-tables",
        action="store_true",
        help="Include DC-save / spell-attack / weapon-attack success rate reference tables.",
    )
    args = parser.parse_args()

    skill_config = Definitions.SkillConfig.DEFAULT
    builds = ExampleSelector.builds() if args.example else BuildSelector.builds()
    writer = HtmlCharacterSheetWriter(
        show_feature_tags=args.feature_tags, source_text=args.source_text
    )
    written_folders = set()
    for build_class in builds.values():
        character = build_class().build()
        output_folder = get_output_folder(character, example=args.example)
        writer.write_character_sheet(
            character,
            skill_config=skill_config,
            include_probability_tables=args.probability_tables,
            output_folder=output_folder,
        )
        written_folders.add(pathlib.Path(output_folder))

    writer.write_blank_character_template("Output/_blank_template")
    remove_stale_character_folders(written_folders, examples=args.example)
