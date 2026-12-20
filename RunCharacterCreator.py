import argparse
import importlib
import inspect
import pathlib
import pkgutil
import shutil

import Builds.Examples
import core.definitions as Definitions
from Builds.CharacterBuilder import BuildClass, CharacterBuilder, is_build_class
from Builds.Characters import (
    Y2024_Artificer_BattleSmith_PetraGearhollow,
    Y2024_Artificer_Cartographer_ObmarStalskagg,
    Y2024_Artificer_Reanimator_Dessie,
    Y2024_Barbarian_Berserker_YmiraSkullcrusher,
    Y2024_Barbarian_WorldTree_DagnyEvergrasp,
    Y2024_Bard_Glamour_IselleMoonweave,
    Y2024_Bard_Glamour_Thomas,
    Y2024_Bard_Lore_TobiasGreyquill,
    Y2024_Bard_Swords_Thomas,
    Y2024_Bard_Valor_Clover,
    Y2024_Bard_Valor_Thomas,
    Y2024_Cleric_Knowledge_ThaddeusLoreweaver,
    Y2024_Cleric_Light_GabrielGreybeard,
    Y2024_Cleric_Light_SolenneBrightward,
    Y2024_Druid_Moon_Maggie,
    Y2024_Druid_Moon_UrsalineNightpelt,
    Y2024_Fighter_BattleMaster_ReynardSteelvow,
    Y2024_Fighter_Champion_OsricIronheart,
    Y2024_Fighter_Champion_TaliaSwiftguard,
    Y2024_Monk_Elements_KiviJatti,
    Y2024_Monk_Elements_KragStormfist,
    Y2024_Monk_Shadow_UmbraSilentfang,
    Y2024_Paladin_Devotion_Edmund,
    Y2024_Paladin_Devotion_ElricPactsworn,
    Y2024_Paladin_Glory_BalderSunoath,
    Y2024_Paladin_Vengeance_NadiaIronvow,
    Y2024_Ranger_BeastMaster_OrinPackleader,
    Y2024_Ranger_Drakewarden_Hanna,
    Y2024_Ranger_GloomStalker_NyxShadowtracker,
    Y2024_Rogue_ArcaneTrickster_ThumSchtock,
    Y2024_Rogue_Assassin_LysandraNightblade,
    Y2024_Rogue_ShadowMonk_KagenVoidstep,
    Y2024_Sorcerer_Draconic_IgnatiaEmberscale,
    Y2024_Warlock_Archfey_CaelumBladefey,
    Y2024_Warlock_Archfey_WrennaThornpact,
    Y2024_Wizard_Bladesinger_IlyanaBladesong,
    Y2024_Wizard_Divination_PercivalFarsight,
)
from Builds.Tests import (
    SpellSlotTestPaladin4Wizard3,
    SpellSlotTestPaladin5,
    SpellSlotTestWizard3Warlock3,
    SpellSlotTestWizard5,
)
from presentation.character_sheet_writers import (
    HtmlCharacterSheetWriter,
    get_output_folder,
)


class BuildSelector:
    @staticmethod
    def builds() -> dict[str, BuildClass]:
        return {
            "Y2024_Artificer_BattleSmith_PetraGearhollow": Y2024_Artificer_BattleSmith_PetraGearhollow.Y2024ArtificerBattleSmithPetraGearhollowCharacterBuilder,
            "Y2024_Artificer_Cartographer_ObmarStalskagg": Y2024_Artificer_Cartographer_ObmarStalskagg.Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
            "Y2024_Artificer_Reanimator_Dessie": Y2024_Artificer_Reanimator_Dessie.Y2024ArtificerReanimatorDessieCharacterBuilder,
            "Y2024_Barbarian_Berserker_YmiraSkullcrusher": Y2024_Barbarian_Berserker_YmiraSkullcrusher.Y2024BarbarianBerserkerYmiraSkullcrusherCharacterBuilder,
            "Y2024_Barbarian_WorldTree_DagnyEvergrasp": Y2024_Barbarian_WorldTree_DagnyEvergrasp.Y2024BarbarianWorldTreeDagnyEvergraspCharacterBuilder,
            "Y2024_Bard_Glamour_IselleMoonweave": Y2024_Bard_Glamour_IselleMoonweave.Y2024BardGlamourIselleMoonweaveCharacterBuilder,
            "Y2024_Bard_Glamour_Thomas": Y2024_Bard_Glamour_Thomas.Y2024BardGlamourThomasCharacterBuilder,
            "Y2024_Bard_Lore_TobiasGreyquill": Y2024_Bard_Lore_TobiasGreyquill.Y2024BardLoreTobiasGreyquillCharacterBuilder,
            "Y2024_Bard_Swords_Thomas": Y2024_Bard_Swords_Thomas.Y2024BardSwordsThomasCharacterBuilder,
            "Y2024_Bard_Valor_Clover": Y2024_Bard_Valor_Clover.Y2024BardValorCloverCharacterBuilder,
            "Y2024_Bard_Valor_Thomas": Y2024_Bard_Valor_Thomas.Y2024BardValorThomasCharacterBuilder,
            "Y2024_Cleric_Knowledge_ThaddeusLoreweaver": Y2024_Cleric_Knowledge_ThaddeusLoreweaver.Y2024ClericKnowledgeThaddeusLoreweaverCharacterBuilder,
            "Y2024_Cleric_Light_SolenneBrightward": Y2024_Cleric_Light_SolenneBrightward.Y2024ClericLightSolenneBrightwardCharacterBuilder,
            "Y2024_Cleric_Light_GabrielGreybeard": Y2024_Cleric_Light_GabrielGreybeard.Y2024ClericLightGabrielGreybeardCharacterBuilder,
            "Y2024_Druid_Moon_Maggie": Y2024_Druid_Moon_Maggie.Y2024DruidMoonMaggieCharacterBuilder,
            "Y2024_Druid_Moon_UrsalineNightpelt": Y2024_Druid_Moon_UrsalineNightpelt.Y2024DruidMoonUrsalineNightpeltCharacterBuilder,
            "Y2024_Monk_Elements_KragStormfist": Y2024_Monk_Elements_KragStormfist.Y2024MonkElementsKragStormfistCharacterBuilder,
            "Y2024_Fighter_BattleMaster_ReynardSteelvow": Y2024_Fighter_BattleMaster_ReynardSteelvow.Y2024FighterBattleMasterReynardSteelvowCharacterBuilder,
            "Y2024_Fighter_Champion_OsricIronheart": Y2024_Fighter_Champion_OsricIronheart.Y2024FighterChampionOsricIronheartCharacterBuilder,
            "Y2024_Fighter_Champion_TaliaSwiftguard": Y2024_Fighter_Champion_TaliaSwiftguard.Y2024FighterChampionTaliaSwiftguardCharacterBuilder,
            "Y2024_Monk_Shadow_UmbraSilentfang": Y2024_Monk_Shadow_UmbraSilentfang.Y2024MonkShadowUmbraSilentfangCharacterBuilder,
            "Y2024_Monk_Elements_KiviJatti": Y2024_Monk_Elements_KiviJatti.Y2024MonkElementsKiviJattiCharacterBuilder,
            "Y2024_Paladin_Glory_BalderSunoath": Y2024_Paladin_Glory_BalderSunoath.Y2024PaladinGloryBalderSunoathCharacterBuilder,
            "Y2024_Paladin_Vengeance_NadiaIronvow": Y2024_Paladin_Vengeance_NadiaIronvow.Y2024PaladinVengeanceNadiaIronvowCharacterBuilder,
            "Y2024_Paladin_Devotion_ElricPactsworn": Y2024_Paladin_Devotion_ElricPactsworn.Y2024PaladinDevotionElricPactswornCharacterBuilder,
            "Y2024_Paladin_Devotion_Edmund": Y2024_Paladin_Devotion_Edmund.Y2024PaladinDevotionEdmundCharacterBuilder,
            "Y2024_Ranger_BeastMaster_OrinPackleader": Y2024_Ranger_BeastMaster_OrinPackleader.Y2024RangerBeastMasterOrinPackleaderCharacterBuilder,
            "Y2024_Ranger_Drakewarden_Hanna": Y2024_Ranger_Drakewarden_Hanna.Y2024RangerDrakewardenHannaCharacterBuilder,
            "Y2024_Ranger_GloomStalker_NyxShadowtracker": Y2024_Ranger_GloomStalker_NyxShadowtracker.Y2024RangerGloomStalkerNyxShadowtrackerCharacterBuilder,
            "Y2024_Rogue_ArcaneTrickster_ThumSchtock": Y2024_Rogue_ArcaneTrickster_ThumSchtock.Y2024RogueArcaneTricksterThumSchtockCharacterBuilder,
            "Y2024_Rogue_Assassin_LysandraNightblade": Y2024_Rogue_Assassin_LysandraNightblade.Y2024RogueAssassinLysandraNightbladeCharacterBuilder,
            "Y2024_Rogue_ShadowMonk_KagenVoidstep": Y2024_Rogue_ShadowMonk_KagenVoidstep.Y2024RogueShadowMonkKagenVoidstepCharacterBuilder,
            "Y2024_Sorcerer_Draconic_IgnatiaEmberscale": Y2024_Sorcerer_Draconic_IgnatiaEmberscale.Y2024SorcererDraconicIgnatiaEmberscaleCharacterBuilder,
            "Y2024_Warlock_Archfey_WrennaThornpact": Y2024_Warlock_Archfey_WrennaThornpact.Y2024WarlockArchfeyWrennaThornpactCharacterBuilder,
            "Y2024_Warlock_Archfey_CaelumBladefey": Y2024_Warlock_Archfey_CaelumBladefey.Y2024WarlockArchfeyCaelumBladefeyCharacterBuilder,
            "Y2024_Wizard_Bladesinger_IlyanaBladesong": Y2024_Wizard_Bladesinger_IlyanaBladesong.Y2024WizardBladesingerIlyanaBladesongCharacterBuilder,
            "Y2024_Wizard_Divination_PercivalFarsight": Y2024_Wizard_Divination_PercivalFarsight.Y2024WizardDivinationPercivalFarsightCharacterBuilder,
            "SpellSlotTestWizard5": SpellSlotTestWizard5.SpellSlotTestWizard5CharacterBuilder,
            "SpellSlotTestPaladin5": SpellSlotTestPaladin5.SpellSlotTestPaladin5CharacterBuilder,
            "SpellSlotTestPaladin4Wizard3": SpellSlotTestPaladin4Wizard3.SpellSlotTestPaladin4Wizard3CharacterBuilder,
            "SpellSlotTestWizard3Warlock3": SpellSlotTestWizard3Warlock3.SpellSlotTestWizard3Warlock3CharacterBuilder,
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
            Builds.Examples.__path__, prefix=f"{Builds.Examples.__name__}."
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
        help="Create character sheets for all example builds in Builds/Examples instead "
        "of the default builds in RunCharacterCreator.py.",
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
        writer.write_character_sheet(
            character,
            skill_config=skill_config,
            include_probability_tables=args.probability_tables,
        )
        written_folders.add(pathlib.Path(get_output_folder(character)))

    writer.write_blank_character_template("Output/_blank_template")
    remove_stale_character_folders(written_folders, examples=args.example)
