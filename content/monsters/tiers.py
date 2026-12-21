"""Where a monster's stat block is filed: the cr_<tier> folder its challenge
rating belongs in. Light on purpose: generate_monsters.py imports it to
decide where to write, without importing the stat block modules it is about
to overwrite (catalog.py imports those)."""

from pathlib import Path

from rules.numbers import CR_TO_XP

MONSTERS_DIR = Path(__file__).resolve().parent


def cr_to_tier(cr: str) -> int:
    """The tier a CR's monsters are filed under: a fraction (1/8, 1/4, 1/2)
    is 0, an integer is itself. Raises ValueError for a CR not in CR_TO_XP."""
    cr = cr.strip()
    if cr not in CR_TO_XP:
        raise ValueError(f"Unrecognized challenge rating: {cr!r}")
    return 0 if "/" in cr else int(cr)


def tier_folder_name(tier: int) -> str:
    """The folder a tier's monsters are in: tier 5 is cr_5."""
    return f"cr_{tier}"
