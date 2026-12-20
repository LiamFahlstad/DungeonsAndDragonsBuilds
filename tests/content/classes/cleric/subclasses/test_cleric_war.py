"""Features and level builders of the subclass in
content/classes/cleric/subclasses/cleric_war.py.

Expected values come from its 2024 text in SourceTexts/SubclassTexts2024/
(quoted beside each assertion), never from the engine's own output."""

from engine.character.character import Character
from rules.damage import DamageType
from content.classes.cleric.subclasses import cleric_war
from tests._grants import apply_level, cleric_with_channel_divinity


class TestClericDomainSpellLevels:
    def test_war_domain_spell_counts_by_level(self):
        # SourceTexts/SubclassTexts2024/war_domain.txt - War Domain Spells table:
        # 3: Guiding Bolt, Magic Weapon, Shield of Faith, Spiritual Weapon (4)
        # 5: Crusader's Mantle, Spirit Guardians (2)
        # 7: Fire Shield, Freedom of Movement (2)
        # 9: Hold Monster, Steel Wind Strike (2)
        # (no 13/17 tier for War Domain)
        from content.classes.cleric.subclasses import cleric_war

        sources = cleric_with_channel_divinity()
        apply_level(cleric_war.ClericWarLevel3(), sources)
        assert len(Character(sources).spells) == 4
        apply_level(cleric_war.ClericWarLevel5(), sources)
        assert len(Character(sources).spells) == 4 + 2
        apply_level(cleric_war.ClericWarLevel7(), sources)
        assert len(Character(sources).spells) == 4 + 2 + 2
        apply_level(cleric_war.ClericWarLevel9(), sources)
        assert len(Character(sources).spells) == 4 + 2 + 2 + 2


class TestResistanceAndImmunityGrants:
    def test_war_domain_avatar_of_battle_grants_physical_resistances(
        self, make_sources
    ):
        # SourceTexts/SubclassTexts2024/war_domain.txt, Cleric level 17:
        # "You gain Resistance to Bludgeoning, Piercing, and Slashing damage."
        sources = make_sources()
        sources.add_effect(cleric_war.AvatarOfBattle())
        character = Character(sources)
        for damage_type in (
            DamageType.BLUDGEONING,
            DamageType.PIERCING,
            DamageType.SLASHING,
        ):
            assert character.is_resistant_to_damage(damage_type)
