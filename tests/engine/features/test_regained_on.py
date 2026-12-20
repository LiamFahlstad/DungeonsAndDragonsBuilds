"""RegainedOn (engine/features/feature.py): when a feature's uses come back and
what its card says about it. Feats whose benefit returns "when you finish a
Short or Long Rest" must report RegainedOn.SHORT_OR_LONG_REST, since the
combat UI's short rest only refills features with a short-rest cadence."""

import pytest
from content.feats import epic_boons, general_feats, origin_feats
from engine.features.feature import FeatureUses, RegainedOn
from rules.abilities import Ability
from rules.damage import DamageType
from content.spells import spell_classes as Spells

STR, DEX, CON, INT, WIS, CHA = (
    Ability.STRENGTH,
    Ability.DEXTERITY,
    Ability.CONSTITUTION,
    Ability.INTELLIGENCE,
    Ability.WISDOM,
    Ability.CHARISMA,
)


class TestRegainedOn:
    @pytest.mark.parametrize(
        "feat",
        [
            origin_feats.TirelessReveler(),
            origin_feats.VampireHunter(),
            epic_boons.BoonOfFate(STR),
            epic_boons.BoonOfEruptingSpellpower(INT),
            epic_boons.BoonOfTerror(CHA),
            epic_boons.BoonOfTheSoulDrinker(STR),
            epic_boons.BoonOfSiberys(STR, Spells.Maze, WIS),
        ],
        ids=lambda feat: feat.name,
    )
    def test_short_or_long_rest_feats_refill_on_a_short_rest(
        self, make_character, feat
    ):
        assert feat.regained_on(make_character()) == RegainedOn.SHORT_OR_LONG_REST

    @pytest.mark.parametrize(
        "feat",
        [
            origin_feats.ArcaneInfiltrator(INT),
            origin_feats.PortalJumper(DamageType.RADIANT),
            general_feats.DivinationAdept(4, WIS),
            epic_boons.BoonOfExquisiteRadiance(STR),
            epic_boons.BoonOfFluidForms(WIS),
            epic_boons.BoonOfRevelry(CHA),
        ],
        ids=lambda feat: feat.name,
    )
    def test_long_rest_feats_refill_on_a_long_rest(self, make_character, feat):
        assert feat.regained_on(make_character()) == RegainedOn.LONG_REST

    def test_feat_without_uses_has_nothing_to_regain(self, make_character):
        assert origin_feats.ArcaneEloquence(CHA).regained_on(make_character()) is None

    @pytest.mark.parametrize(
        "cadence,label",
        [
            (RegainedOn.LONG_REST, "long rest"),
            (RegainedOn.SHORT_REST, "short rest"),
            (RegainedOn.SHORT_OR_LONG_REST, "short or long rest"),
            (RegainedOn.INITIATIVE_ROLL, "initiative roll"),
        ],
    )
    def test_the_card_text_comes_from_the_cadence(self, cadence, label):
        assert FeatureUses(1, regain_all=cadence).regain_all_on == label

    def test_a_partial_regain_reads_as_count_and_text(self):
        uses = FeatureUses(
            2, regain_all=RegainedOn.LONG_REST, regain_some=(1, RegainedOn.SHORT_REST)
        )
        assert uses.regain_x_on == (1, "short rest")

    def test_a_cadence_label_overrides_the_card_text_only(self):
        uses = FeatureUses(
            1, regain_all=RegainedOn.LONG_REST, cadence_label="1d4 long rests"
        )
        assert (uses.regain_all, uses.regain_all_on) == (
            RegainedOn.LONG_REST,
            "1d4 long rests",
        )

    def test_a_cadence_must_be_a_regained_on(self):
        with pytest.raises(TypeError):
            FeatureUses(1, regain_all="long rest")  # type: ignore[arg-type]

    def test_other_needs_a_label(self):
        with pytest.raises(ValueError):
            FeatureUses(1, regain_all=RegainedOn.OTHER)
