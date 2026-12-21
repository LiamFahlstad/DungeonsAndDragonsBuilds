import argparse
import pathlib
import shutil

from builds.catalog import CHARACTERS, EXAMPLES, TEST_CHARACTERS
from rules.abilities import SkillConfig
from sheets.character_sheet_writers import HtmlCharacterSheetWriter, get_output_folder
from sheets.interactive_sheet_writer import InteractiveCharacterSheetWriter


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
        help="Create character sheets for the EXAMPLES in builds/catalog.py instead "
        "of its CHARACTERS and TEST_CHARACTERS.",
    )
    parser.add_argument(
        "--feature-tags",
        action="store_true",
        help="Show the tag chips beside each feature's name (duration, "
        "range, save DC and usage roles such as Damage or Heal), and "
        "the usage-role chips on spells. Off by default; the Trigger (Passive, "
        "Action, After Long Rest, ...), Concentration and Ritual tags are always "
        "shown.",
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
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Write the interactive sheet instead of the printable one: one page "
        "per character (interactive/character.html in its folder) for the "
        "screen, showing only what it has at its current level, with clickable "
        "uses, HP, slots and rest buttons saved in the browser.",
    )
    args = parser.parse_args()

    skill_config = SkillConfig.DEFAULT
    builds = EXAMPLES if args.example else CHARACTERS | TEST_CHARACTERS
    writer_class = (
        InteractiveCharacterSheetWriter
        if args.interactive
        else HtmlCharacterSheetWriter
    )
    writer = writer_class(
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

    if not args.interactive:
        writer.write_blank_character_template("Output/_blank_template")
        remove_stale_character_folders(written_folders, examples=args.example)
