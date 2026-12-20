"""Character creation UI.

Usage:
    python run_character_creator_ui.py
    python run_character_creator_ui.py --load-build builds/characters/y2024_barbarian_berserker_ymira_skullcrusher.py

Pick a class, subclass, level, species, skills, feats, spells and equipment,
then press "Generate" to write a runnable build file into
builds/generated_builds/. "Load build…" (or --load-build) preloads any
existing build so you can tweak it.
"""

import argparse

from builds.character_creator import ui as ui

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="D&D character creation UI")
    parser.add_argument(
        "--load-build",
        metavar="PATH",
        help="Preload an existing build file, e.g. builds/characters/y2024_barbarian_berserker_ymira_skullcrusher.py",
    )
    args = parser.parse_args()

    ui.run(load_build_path=args.load_build)
