# DungeonsAndDragonsBuilds

A Python toolkit for building optimized D&D 5e characters and generating
printable HTML character sheets, plus a Qt-based combat simulator and
character-creator GUI.

## Requirements

- Python 3.10+

## Setup

```bash
git clone <this-repo>
cd DungeonsAndDragonsBuilds
pip install -r requirements.txt
```

## Generating character sheets

```bash
python run_character_creator.py             # builds the characters listed in run_character_creator.py
python run_character_creator.py --example   # builds every example in builds/examples instead
```

Generated sheets are written as HTML files to `Output/`.

## Optional tools

These live in the same repo but need extra dependencies, since they aren't
required for the core build engine above.

| Tool | Run with | Extra install |
| --- | --- | --- |
| Character Creator GUI | `python run_character_creator_ui.py` | included in `requirements.txt` (PyQt6) |
| Combat simulator | `python run_combat_simulator.py` | included in `requirements.txt` (PyQt6) |
| Spell/subclass/monster scrapers (`tools/scrapers/`, `tools/monsters/scrape_monsters.py`) | e.g. `python -m tools.scrapers.dnd2024_spell_scraper` | `pip install beautifulsoup4 requests tqdm` |
| Monster power score (CR-relative) | `python tools/monsters/monster_score.py "Air Elemental"` | none |

For every runnable script and flag, see [HOWTO.md](HOWTO.md). For how the code is laid out
and where things go, see [ARCHITECTURE.md](ARCHITECTURE.md).

## Project layout

The top-level folders are layers, each importing only those below it;
[ARCHITECTURE.md](ARCHITECTURE.md) has the full list. In short:

- `rules/`, `combat_effects/`, `engine/`: the rules as values, combat effects as data, and the character engine
- `content/`: every class, subclass, species, feat, spell, item and monster
- `building/` and `builds/`: what a build file uses, and the build files (`builds/characters` are the default builds run by `run_character_creator.py`, `builds/examples` covers every class/subclass combo)
- `sheets/`: the HTML character sheets, cards and stat blocks
- `character_creator/`: the Character Creator GUI
- `combat/` and `campaigns/`: the turn-based combat simulator (Qt UI), and the campaigns it plays
- `tools/`: scripts run by hand (monster tools, scrapers, generators)
- `Output/`: generated character sheets (HTML)

## License

MIT — see [LICENSE](LICENSE).
