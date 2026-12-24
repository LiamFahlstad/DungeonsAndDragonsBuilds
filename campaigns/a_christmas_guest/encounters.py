"""A Christmas Guest: the party and every encounter it can run (format:
campaigns/ENCOUNTERS.md). Each encounter's log is an empty {} until the
encounter is opened, which sets it up from here. After changing this, check it:
python -m tools.prepare_encounters --campaign a_christmas_guest"""

from builds.characters.y2024_cleric_life_pc2 import (
    Y2024ClericLifePC2CharacterBuilder,
)
from builds.characters.y2024_barbarian_berserker_pc1 import (
    Y2024BarbarianBerserkerPC1CharacterBuilder,
)
from builds.characters.y2024_ranger_hunter_pc4 import (
    Y2024RangerHunterPC4CharacterBuilder,
)
from builds.characters.y2024_rogue_assassin_pc3 import (
    Y2024RogueAssassinPC3CharacterBuilder,
)
from builds.characters.y2024_warlock_fiend_pc5 import (
    Y2024WarlockFiendPC5CharacterBuilder,
)
from combat.encounters.config import (
    CampaignSpec,
    CombatantSpec,
    EncounterSpec,
    PartySpec,
)
from content.monsters.cr_0.monsters_homebrew import (
    MischievousChristmasElf,
    NutcrackerSoldier,
    PossessedTeddyBear,
    WrappedPresent,
)
from content.monsters.cr_1.monsters_homebrew import CoalCrow, PresentMimic
from content.monsters.cr_2.monsters_homebrew import RunawayToyTrain
from content.monsters.cr_5.monsters_homebrew import Krampus

CONFIG = CampaignSpec(
    name="a_christmas_guest",
    title="A Christmas Guest",
    description=(
        "A Christmas one-shot for five level 3 players: a family on Christmas Eve, "
        "tricked by Krampus posing as Santa into destroying the three heirlooms that "
        "hold him back. The party is five unnamed template characters (PC 1-5) for "
        "the players to choose from and name; leave out the ones nobody picks."
    ),
    party=PartySpec(
        id="main_party",
        members=[
            Y2024BarbarianBerserkerPC1CharacterBuilder,
            Y2024ClericLifePC2CharacterBuilder,
            Y2024RogueAssassinPC3CharacterBuilder,
            Y2024RangerHunterPC4CharacterBuilder,
            Y2024WarlockFiendPC5CharacterBuilder,
        ],
    ),
    encounters=[
        EncounterSpec(
            id="a_christmas_guest_old_presents",
            title="The Old Christmas Presents",
            description=(
                "Challenge 2 (Generosity), in the attic: a pile of old presents shakes "
                "and bursts open. Two Nutcracker Soldiers and two Possessed Teddy Bears "
                "are out from the start, among three Wrapped Presents. At the end of "
                "each round one present tears open: reveal the toy inside (an Elf, the "
                "other Elf, then the Runaway Toy Train) and remove that present. A "
                "present destroyed first never opens: remove its hidden toy instead. "
                "The Present Mimic waits among them, hidden until someone touches it "
                "or it attacks."
            ),
            difficulty=(
                "High for five level 3 players with every hidden toy (1,180 XP, past the Moderate budget of 1,125); "
                "easier for each present the players break before it opens."
            ),
            monsters=[
                CombatantSpec(
                    NutcrackerSoldier,
                    "Nutcracker Soldier",
                    count=2,
                    group="Nutcracker Soldiers",
                ),
                CombatantSpec(
                    PossessedTeddyBear, "Teddy Bear", count=2, group="Teddy Bears"
                ),
                CombatantSpec(
                    WrappedPresent, "Present", count=3, group="Wrapped Presents"
                ),
                CombatantSpec(
                    MischievousChristmasElf,
                    "Christmas Elf",
                    count=2,
                    hidden_from_players=True,
                ),
                CombatantSpec(RunawayToyTrain, hidden_from_players=True),
                CombatantSpec(PresentMimic, hidden_from_players=True),
            ],
            combatants_per_column=5,
        ),
        EncounterSpec(
            id="a_christmas_guest_krampus",
            title="Krampus",
            description=(
                "The boss fight in the family's house: Krampus and his two Coal Crows, "
                "who mob anyone within 5 feet of him and blind whoever pins him "
                "down. Phase 1, darkness: every light "
                "is out; Krampus takes half damage, attacks against him have "
                "Disadvantage, and Shadow Step works everywhere. The players relight "
                "the fuse box (two players together), the fireplace and the Christmas "
                "tree; with all three lit, his protection is gone. Phase 2: use the "
                "house (stairs, dining table, tree, kitchen, fireplace, furniture). "
                "Phase 3 at 25% HP: he tries to put out the three lights; the players "
                "keep them lit for three rounds or defeat him."
            ),
            difficulty=(
                "Beyond High for five level 3 players (2,200 XP, High 2,000); High on the 1.5x boss budgets. On top of the darkness phase, which protects only Krampus."
            ),
            boss=True,
            monsters=[
                CombatantSpec(Krampus),
                CombatantSpec(CoalCrow, "Coal Crow", count=2, group="Coal Crows"),
            ],
        ),
    ],
)
