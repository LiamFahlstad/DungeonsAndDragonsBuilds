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
| Spell/subclass/monster scrapers (`scrapers/`, `combat/tools/scrape_monsters.py`) | e.g. `python -m scrapers.dnd2024_spell_scraper` | `pip install beautifulsoup4 requests tqdm` |
| Monster power score (CR-relative) | `python combat/tools/monster_score.py "Air Elemental"` | none |

For every runnable script and flag, see [HOWTO.md](HOWTO.md).

## Project layout

- `builds/` — character builders; `builds/characters` are the default builds run by `run_character_creator.py`, `builds/examples` covers every class/subclass combo
- `character_content/` — game content (per-class/subclass features, species, feats, items) used by the builders
- `character_content/spells/`, `character_content/invocations/`, `character_content/tool_proficiencies/` — game data (spells, eldritch invocations, tools)
- `combat/` — turn-based combat simulator (Qt UI) and monster stat blocks
- `scrapers/` — scripts that pull spell/subclass/monster data from external wikis into the JSON files under `character_content/spells/` and `combat/`
- `Output/` — generated character sheets (HTML)

## License

MIT — see [LICENSE](LICENSE).
