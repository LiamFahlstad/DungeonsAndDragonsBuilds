"""Curse of the Lich: the party and every encounter it can run (format:
campaigns/ENCOUNTERS.md). Each encounter's log is an empty {} until the
encounter is opened, which sets it up from here. After changing this, check it:
python -m tools.prepare_encounters --campaign curse_of_the_lich"""

from builds.characters.y2024_artificer_cartographer_obmar_stalskagg import (
    Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
)
from builds.characters.y2024_bard_valor_clover import (
    Y2024BardValorCloverCharacterBuilder,
)
from builds.characters.y2024_cleric_light_gabriel_greybeard import (
    Y2024ClericLightGabrielGreybeardCharacterBuilder,
)
from builds.characters.y2024_monk_elements_kivi_jatti import (
    Y2024MonkElementsKiviJattiCharacterBuilder,
)
from builds.characters.y2024_paladin_devotion_edmund import (
    Y2024PaladinDevotionEdmundCharacterBuilder,
)
from builds.characters.y2024_rogue_arcane_trickster_thum_schtock import (
    Y2024RogueArcaneTricksterThumSchtockCharacterBuilder,
)
from builds.characters.y2024_sorcerer_wild_magic_plos_smorficka import (
    Y2024SorcererWildMagicPlosSmorfickaCharacterBuilder,
)
from combat.encounters.config import (
    CampaignSpec,
    CombatantSpec,
    EncounterSpec,
    PartySpec,
)
from content.monsters.cr_0.monsters import GoblinMinion, GoblinWarrior, Worg
from content.monsters.cr_0.monsters_homebrew import (
    Accursed,
    ArmoredAccursed,
    BrainBloatedAccursed,
    CurseHighAccursed,
    FreshAccursed,
    PhysicalAccursed,
    TyrDwarfOfStonehill,
)
from content.monsters.cr_1.monsters import GoblinBoss
from content.monsters.cr_1.monsters_homebrew import (
    AccursedGroupOf3,
    CommonCultist,
    CurseBodyBroken,
    CurseChannelerOfTheBlackTongues,
    CurseCracked,
    CurseMindBroken,
    GreypawCR1,
    HaratCR1,
    Marda,
)
from content.monsters.cr_2.monsters import Priest
from content.monsters.cr_2.monsters_homebrew import (
    AccursedGroupOf5,
    GreypawCR2,
    HaratCR2,
    PriestOfTheBlackTongues,
)
from content.monsters.cr_3.monsters import GoblinHexer
from content.monsters.cr_3.monsters_homebrew import (
    CantorOfTheBlackChoir,
    GarronTheKindly,
    SerCaldusTheVowOfSilence,
)
from content.monsters.cr_4.monsters_homebrew import (
    BraudTheBroad,
    GoblinKingCR4,
    MarshalVirel,
    VoldWarlordOfTheBlackTongues,
)
from content.monsters.cr_6.monsters_homebrew import (
    ManifestationOfDurmor,
    TheMouthThatWalks,
)
from content.monsters.cr_7.monsters_homebrew import HaraldCursed

# Who takes part (an encounter's `players`). Kivi died in Cursed Harald and
# Plös joined after it. The party's members list both, since the fights already
# played are replayed with Kivi.
ORIGINAL_PARTY = ["Obmar", "Edmund", "Clover", "Gabriel", "Thum", "Kivi"]
POST_KIVI_DEATH = ["Obmar", "Edmund", "Clover", "Gabriel", "Thum", "Plös"]

CONFIG = CampaignSpec(
    name="curse_of_the_lich",
    title="Curse of the Lich",
    description="The tracked six-player campaign. Every encounter below is logged in combat_logs/<id>.json, empty until it's opened, then set up from its encounter below.",
    party=PartySpec(
        id="main_party",
        members=[
            Y2024ArtificerCartographerObmarStalskaggCharacterBuilder,
            Y2024PaladinDevotionEdmundCharacterBuilder,
            Y2024BardValorCloverCharacterBuilder,
            Y2024ClericLightGabrielGreybeardCharacterBuilder,
            Y2024RogueArcaneTricksterThumSchtockCharacterBuilder,
            Y2024MonkElementsKiviJattiCharacterBuilder,
            Y2024SorcererWildMagicPlosSmorfickaCharacterBuilder,
        ],
    ),
    encounters=[
        EncounterSpec(
            id="ashelm_church",
            title="Ashelm Church",
            description="The accursed ambush at the church: three groups of five Accursed and one group of three.",
            players=ORIGINAL_PARTY,
            monsters=[
                CombatantSpec(AccursedGroupOf5, "(1) Accursed Group of 5"),
                CombatantSpec(AccursedGroupOf5, "(2) Accursed Group of 5"),
                CombatantSpec(AccursedGroupOf5, "(3) Accursed Group of 5"),
                CombatantSpec(AccursedGroupOf3, "Accursed Group of 3"),
            ],
        ),
        EncounterSpec(
            id="goblin_scouting_party",
            title="Goblin Scouting Party",
            description="A goblin scouting party, with Greypaw fighting alongside the party.",
            difficulty="Balanced for three level 3 players (Edmund, Clover, Kivi).",
            players=["Edmund", "Clover", "Kivi"],
            monsters=[
                CombatantSpec(GoblinBoss, "Goblin Boss", count=2),
                CombatantSpec(GoblinWarrior, "Goblin Warrior", count=4),
                CombatantSpec(GoblinMinion, "Goblin Minion", count=2),
            ],
            allies=[
                CombatantSpec(GreypawCR1, "Greypaw (Ally)"),
            ],
            combatants_per_column=5,
        ),
        EncounterSpec(
            id="goblin_warband_ambush",
            title="Goblin Warband Ambush",
            description="A goblin warband with hexers and worgs ambushes the party; Greypaw fights alongside them.",
            difficulty="High for the full party (6x level 4, Moderate 2250, High 3000): 2500 XP, 2300 net of Greypaw.",
            players=ORIGINAL_PARTY,
            monsters=[
                CombatantSpec(GoblinHexer, "Goblin Hexer", count=2),
                CombatantSpec(GoblinBoss, "Goblin Boss", count=3),
                CombatantSpec(Worg, "Worg", count=2, group="Worgs"),
                CombatantSpec(
                    GoblinWarrior,
                    "Goblin Warrior A",
                    count=3,
                    group="Goblin Warriors A",
                ),
                CombatantSpec(
                    GoblinWarrior,
                    "Goblin Warrior B",
                    count=3,
                    group="Goblin Warriors B",
                ),
            ],
            allies=[
                CombatantSpec(GreypawCR1, "Greypaw (Ally)"),
            ],
            combatants_per_column=5,
        ),
        EncounterSpec(
            id="goblin_warband_ambush_friendly_goblins",
            title="Goblin Warband Ambush (Friendly Goblins)",
            description="The goblin warband ambush, with a band of friendly goblins fighting alongside the party and Greypaw. A fourth goblin boss and three more goblin warriors join the warband to keep the difficulty the same.",
            difficulty="High for the full party (6x level 4, Moderate 2250, High 3000): 2850 XP, 2300 net of Greypaw and the friendly goblins.",
            players=ORIGINAL_PARTY,
            monsters=[
                CombatantSpec(
                    GoblinHexer, "Goblin Hexer", count=2, group="Goblin Hexers"
                ),
                CombatantSpec(
                    GoblinBoss, "Goblin Boss A", count=2, group="Goblin Bosses A"
                ),
                CombatantSpec(
                    GoblinBoss, "Goblin Boss B", count=2, group="Goblin Bosses B"
                ),
                CombatantSpec(Worg, "Worg", count=2, group="Worgs"),
                CombatantSpec(
                    GoblinWarrior,
                    "Goblin Warrior A",
                    count=3,
                    group="Goblin Warriors A",
                ),
                CombatantSpec(
                    GoblinWarrior,
                    "Goblin Warrior B",
                    count=3,
                    group="Goblin Warriors B",
                ),
                CombatantSpec(
                    GoblinWarrior,
                    "Goblin Warrior C",
                    count=3,
                    group="Goblin Warriors C",
                ),
            ],
            allies=[
                CombatantSpec(GreypawCR1, "Greypaw (Ally)"),
                CombatantSpec(GoblinBoss, "Katt"),
                CombatantSpec(GoblinWarrior, "Mask", group="Friendly Goblin Warriors"),
                CombatantSpec(GoblinWarrior, "Bror", group="Friendly Goblin Warriors"),
                CombatantSpec(
                    GoblinWarrior, "Kamrat", group="Friendly Goblin Warriors"
                ),
            ],
            combatants_per_column=5,
        ),
        EncounterSpec(
            id="wrath_of_durmor",
            title="Wrath of Durmor",
            description="The Manifestation of Durmor and the Goblin King fight side by side; Greypaw and Harat fight alongside the party.",
            difficulty="High for the full party (6x level 4): 3400 XP, 3000 net of Greypaw and Harat.",
            players=ORIGINAL_PARTY,
            monsters=[
                CombatantSpec(ManifestationOfDurmor, "Manifestation of Durmor"),
                CombatantSpec(GoblinKingCR4, "Goblin King"),
            ],
            allies=[
                CombatantSpec(GreypawCR1, "Greypaw (Ally)"),
                CombatantSpec(HaratCR1, "Harat (Ally)"),
            ],
        ),
        EncounterSpec(
            id="black_tongues_skirmish",
            title="Black Tongues Skirmish",
            description="Two Common Cultists with two Accursed.",
            players=POST_KIVI_DEATH,
            monsters=[
                CombatantSpec(CommonCultist, "Common Cultist", count=2),
                CombatantSpec(Accursed, "Accursed", count=2),
            ],
        ),
        EncounterSpec(
            id="yellow_capes_patrol",
            title="Yellow Capes Patrol",
            description="Marshal Virel with two Yellow Cape Enforcers.",
            players=POST_KIVI_DEATH,
            monsters=[
                CombatantSpec(MarshalVirel, "Marshal Virel"),
                CombatantSpec(Priest, "Yellow Cape Enforcer", count=2),
            ],
        ),
        EncounterSpec(
            id="black_tongues_ritual",
            title="Black Tongues Ritual",
            description="The Priest of the Black Tongues with an Accursed Brute, an Accursed Warden and a group of five Accursed.",
            players=POST_KIVI_DEATH,
            monsters=[
                CombatantSpec(PriestOfTheBlackTongues, "Priest of the Black Tongues"),
                CombatantSpec(PhysicalAccursed, "Accursed Brute"),
                CombatantSpec(ArmoredAccursed, "Accursed Warden"),
                CombatantSpec(AccursedGroupOf5, "Accursed Group"),
            ],
        ),
        EncounterSpec(
            id="yellow_capes_last_stand",
            title="Yellow Capes' Last Stand",
            description="Garron the Kindly and Ser Caldus, the Vow of Silence.",
            players=POST_KIVI_DEATH,
            monsters=[
                CombatantSpec(GarronTheKindly, "Garron the Kindly"),
                CombatantSpec(
                    SerCaldusTheVowOfSilence, "Ser Caldus - The Vow of Silence"
                ),
            ],
        ),
        EncounterSpec(
            id="mouth_that_walks",
            title="The Mouth That Walks",
            description="The Mouth That Walks and the Cantor of the Black Choir, with two Accursed.",
            players=POST_KIVI_DEATH,
            monsters=[
                CombatantSpec(TheMouthThatWalks, "The Mouth That Walks"),
                CombatantSpec(CantorOfTheBlackChoir, "Cantor of the Black Choir"),
                CombatantSpec(Accursed, "Accursed", count=2),
            ],
        ),
        EncounterSpec(
            id="curse_broken_horde",
            title="The Curse-Broken Horde",
            description="A horde of Accursed the curse has twisted into new shapes: Curse Cracked, Curse Body Broken and Curse Mind Broken, with Brain-Bloated and Curse-High Accursed among them. Four Fresh Accursed are hidden at the start: reveal them when the newly dead rise mid-fight.",
            difficulty="Moderate for the post Kivi death party (5x level 4 and Plös at 5, Moderate 2625, High 3600): 2300 XP; 2100 if the Fresh Accursed never rise.",
            players=POST_KIVI_DEATH,
            monsters=[
                CombatantSpec(CurseMindBroken, "Curse Mind Broken", count=2),
                CombatantSpec(
                    CurseBodyBroken,
                    "Curse Body Broken",
                    count=3,
                    group="Curse Body Broken",
                ),
                CombatantSpec(
                    CurseCracked, "Curse Cracked", count=3, group="Curse Cracked"
                ),
                CombatantSpec(BrainBloatedAccursed, "Brain-Bloated Accursed", count=2),
                CombatantSpec(
                    CurseHighAccursed,
                    "Curse-High Accursed",
                    count=3,
                    group="Curse-High Accursed",
                ),
                CombatantSpec(
                    FreshAccursed,
                    "Fresh Accursed",
                    count=4,
                    group="Fresh Accursed",
                    hidden_from_players=True,
                ),
            ],
            combatants_per_column=5,
        ),
        EncounterSpec(
            id="cursed_braud_and_marda",
            title="Cursed Braud and Marda",
            description="Braud the Broad and Marda, friends of the party, turned into Accursed. Braud still shields Marda; the curse's special zombies fight at their side: two Curse Cracked, two Curse Body Broken and a Curse Mind Broken. Harat fights alongside the party.",
            difficulty="High for five level 4 players (everyone but Kivi; Moderate 1875, High 2500): 2300 XP, 2100 net of Harat.",
            players=["Obmar", "Edmund", "Clover", "Gabriel", "Thum"],
            monsters=[
                CombatantSpec(BraudTheBroad, "Braud the Broad"),
                CombatantSpec(Marda, "Marda"),
                CombatantSpec(
                    CurseCracked, "Curse Cracked", count=2, group="Curse Cracked"
                ),
                CombatantSpec(
                    CurseBodyBroken,
                    "Curse Body Broken",
                    count=2,
                    group="Curse Body Broken",
                ),
                CombatantSpec(CurseMindBroken, "Curse Mind Broken"),
            ],
            allies=[
                CombatantSpec(HaratCR1, "Harat (Ally)"),
            ],
            combatants_per_column=5,
        ),
        EncounterSpec(
            id="cursed_harald",
            title="Cursed Harald",
            description="Harald, Clan Leader of Stonehill, pumped full of cursed energy by the Black Tongues, and Vold, the orc warlord who leads them. The curse has woken the storm in his hammer, Lightning: when Stormfall recharges, he brings it down and lightning tears through everyone of his choice within 15 feet (DC 15 Dexterity, 44 (8d10) Lightning and Prone, half on a success), so don't crowd him. Three Curse Channelers stand back propping Harald up: each one spends its Bonus Action chanting to give him +1 AC (AC 20 with all three) and its Reaction healing him 5 (1d6 + 2) Hit Points when he's attacked, so the party should take them out first, but each one bursts with the curse when it dies. Four Accursed shamble between the channelers and the party, a thin screen to cut through on the way. Setup: Harald and Vold hold the front; the channelers chant 40-50 feet behind them, on higher ground or behind half cover, still within 60 feet, with the Accursed between them and the front. Show the link: black threads of curse run from each channeler's mouth into Harald and flicker out when one falls. Clover and Thum are away; Greypaw, Harat, Tyr and three friendly goblin warriors fight alongside the other four.",
            difficulty="Boss fight built as about 1.2x High for the full party (6x level 4, High 3000): 4700 XP, 3550 net of Greypaw, Harat, Tyr and the friendly goblins. With Clover and Thum away, the four taking part face about 1.8x their High budget (2000), 1.2x their boss-fight High (3000).",
            boss=True,
            players=["Obmar", "Edmund", "Gabriel", "Kivi"],
            monsters=[
                CombatantSpec(HaraldCursed, "Harald"),
                CombatantSpec(VoldWarlordOfTheBlackTongues, "Vold"),
                CombatantSpec(
                    CurseChannelerOfTheBlackTongues,
                    "Curse Channeler",
                    count=3,
                    group="Curse Channelers",
                ),
                CombatantSpec(Accursed, "Accursed", count=4, group="Accursed"),
            ],
            allies=[
                CombatantSpec(GreypawCR2, "Greypaw (Ally)"),
                CombatantSpec(HaratCR2, "Harat (Ally)"),
                CombatantSpec(TyrDwarfOfStonehill, "Tyr (Ally)"),
                CombatantSpec(GoblinWarrior, "Mask", group="Friendly Goblin Warriors"),
                CombatantSpec(GoblinWarrior, "Bror", group="Friendly Goblin Warriors"),
                CombatantSpec(
                    GoblinWarrior, "Kamrat", group="Friendly Goblin Warriors"
                ),
            ],
            combatants_per_column=5,
        ),
    ],
)
