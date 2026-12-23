from rules.creatures import CreatureSize
from rules.abilities import Skill
from engine.features.feature import Feature, FeatureTrigger
from combat_effects.combat_effect import CombatEffect
from engine.features.improvements import SkillProficiencyChoice
from engine.ledger.ledger_writer import LedgerWriter
from engine.character.view import CharacterView
from engine.features.feature_text import Block, Facts
from rules.sourcebooks import Sourcebook
from engine.character.grants import Grants
from content.feats import origin_feats
from content.species.species_builder import SpeciesBuilder

SPEED = 30  # Given by your species
HUMAN_SIZES = (CreatureSize.MEDIUM, CreatureSize.SMALL)  # Chosen with the species


class Resourceful(Feature):
    def __init__(self):
        super().__init__(
            usage_tags=["buff"],
            name="Resourceful",
            origin="Human Trait",
            trigger=FeatureTrigger.AFTER_LONG_REST,
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Long Rest", "Gain Heroic Inspiration"),))]

    def get_description(self, character: CharacterView) -> str:
        return "You gain Heroic Inspiration whenever you finish a Long Rest.\n"

    def combat_effects(self, character: CharacterView) -> list[CombatEffect]:
        # Heroic Inspiration after a Long Rest: nothing to apply.
        return []


class Skillful(Feature):
    def __init__(self, skill: Skill):
        self.skill = skill
        super().__init__(
            name="Skillful", origin="Human Trait", trigger=FeatureTrigger.PASSIVE
        )
        self._choice = SkillProficiencyChoice(
            [skill], list(Skill), count=1, error_prefix="Skillful"
        )

    def apply(self, ledger_writer: LedgerWriter):
        self._choice.apply(ledger_writer)

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [Facts((("Skill proficiency", self.skill.value),))]

    def get_description(self, character: CharacterView) -> str:
        return f"You gain proficiency in the {self.skill.value} skill."


class Versatile(Feature):
    def __init__(self):
        super().__init__(
            name="Versatile", origin="Human Trait", trigger=FeatureTrigger.PASSIVE
        )

    def get_improved_description(self, character: CharacterView) -> list[Block]:
        return [
            Facts(
                (
                    ("Feat", "An Origin feat of your choice (see 'Feats')"),
                    ("Recommended", "Skilled"),
                )
            ),
        ]

    def get_description(self, character: CharacterView) -> str:
        return "You gain an Origin feat of your choice (see 'Feats'). Skilled is recommended.\n"


class HumanSpeciesBuilder(SpeciesBuilder):
    def __init__(
        self,
        origin_feat: origin_feats.OriginFeat,
        skill_proficiency: Skill,
        size: CreatureSize = CreatureSize.MEDIUM,
    ):
        if size not in HUMAN_SIZES:
            raise ValueError(f"A Human is Medium or Small, not {size.value}.")
        self.origin_feat = origin_feat
        self.skill_proficiency = skill_proficiency
        self.size = size
        super().__init__(
            name="Human",
            source=Sourcebook.PLAYERS_HANDBOOK,
        )

    def _grant(self, data: Grants) -> None:
        data.base_speed = SPEED  # Given by your species
        data.size = self.size  # Chosen when you select this species

        data.add_feature(Resourceful())
        data.add_feature(Skillful(self.skill_proficiency))
        data.add_feature(Versatile())

        self.origin_feat.grant_to(data)
