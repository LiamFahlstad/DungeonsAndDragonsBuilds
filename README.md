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
python RunCharacterCreator.py             # builds the characters listed in RunCharacterCreator.py
python RunCharacterCreator.py --example   # builds every example in Builds/Examples instead
```

Generated sheets are written as HTML files to `Output/`.

## Optional tools

These live in the same repo but need extra dependencies, since they aren't
required for the core build engine above.

| Tool | Run with | Extra install |
| --- | --- | --- |
| Character Creator GUI | `python RunCharacterCreatorUI.py` | included in `requirements.txt` (PyQt6) |
| Combat simulator | `python RunCombatSimulator.py` | included in `requirements.txt` (PyQt6) |
| Spell/subclass/monster scrapers (`scrapers/`, `Combat/Tools/scrape_monsters.py`) | e.g. `python -m scrapers.dnd2024_spell_scraper` | `pip install beautifulsoup4 requests tqdm` |
| Monster power score (CR-relative) | `python Combat/Tools/monster_score.py "Air Elemental"` | none |

For every runnable script and flag, see [HOWTO.md](HOWTO.md).

## Project layout

- `Builds/` — character builders; `Builds/Characters` are the default builds run by `RunCharacterCreator.py`, `Builds/Examples` covers every class/subclass combo
- `CharacterContent/` — game content (per-class/subclass features, species, feats, items) used by the builders
- `CharacterContent/Spells/`, `CharacterContent/Invocations/`, `CharacterContent/ToolProficiencies/` — game data (spells, eldritch invocations, tools)
- `Combat/` — turn-based combat simulator (Qt UI) and monster stat blocks
- `scrapers/` — scripts that pull spell/subclass/monster data from external wikis into the JSON files under `CharacterContent/Spells/` and `Combat/`
- `Output/` — generated character sheets (HTML)

## License

MIT — see [LICENSE](LICENSE).
