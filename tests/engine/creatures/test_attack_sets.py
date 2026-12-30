"""The attacks a Multiattack makes, as fields (AttackSet), and the text a
structured Multiattack writes from them.

Expected texts are the stat blocks' own wording: "makes two Rend attacks",
"makes one Bite attack and two Claw attacks", "makes two attacks, using Bite,
Claw, or Harpoon in any combination". The Accursed Group's is by the Hit
Points it has left: "50-41: 5 attacks, 40-31: 4 attacks, 30-21: 3 attacks,
20-11: 2 attacks, 10-1: 1 attack"."""

import pytest

from content.monsters.cr_1.monsters_homebrew import AccursedGroupOf3
from content.monsters.cr_2.monsters_homebrew import AccursedGroupOf5
from engine.creatures.monster_abilities import AttackSet, Multiattack


def _text(*attacks: AttackSet, **options) -> str:
    return Multiattack(creature_name="troll", attacks=attacks, **options).description


def test_a_multiattack_writes_its_attacks():
    assert _text(AttackSet(2, ("Rend",))) == "The troll makes two Rend attacks."
    assert _text(AttackSet(1, ("Bite",)), AttackSet(2, ("Claw",))) == (
        "The troll makes one Bite attack and two Claw attacks."
    )
    assert _text(
        AttackSet(1, ("Bite",)), AttackSet(1, ("Claw",)), AttackSet(2, ("Tail",))
    ) == ("The troll makes one Bite attack, one Claw attack, and two Tail attacks.")
    assert _text(AttackSet(2, ("Mace", "Sling"))) == (
        "The troll makes two attacks, using Mace or Sling in any combination."
    )
    assert _text(AttackSet(3, ("Bite", "Claw", "Harpoon"))) == (
        "The troll makes three attacks, using Bite, Claw, or Harpoon in any"
        " combination."
    )


def test_attacks_text_is_said_instead_of_the_attacks():
    worded = "two attacks, using Shortsword and Longbow in any combination"
    attacks = AttackSet(2, ("Shortsword", "Longbow"))
    assert _text(attacks, attacks_text=worded) == f"The troll makes {worded}."


def test_a_set_that_attacks_with_nothing_is_refused():
    with pytest.raises(ValueError, match="at least 1 attack"):
        AttackSet(0, ("Rend",))
    with pytest.raises(ValueError, match="name of an attack"):
        AttackSet(2, ())
    with pytest.raises(ValueError, match="hp_each"):
        AttackSet(2, ("Rend",), hp_each=0)


def test_most_sets_make_every_attack_at_any_hit_points():
    assert AttackSet(3, ("Rend",)).count_at(1) == 3


@pytest.mark.parametrize("group, most", [(AccursedGroupOf3, 3), (AccursedGroupOf5, 5)])
def test_a_group_attacks_once_for_each_ten_hit_points_left(group, most):
    [multiattack] = [a for a in group().actions if a.name == "Multiattack"]
    [attacks] = multiattack.attacks
    assert attacks.names == ("Smash", "Grab")
    expected = {50: 5, 41: 5, 40: 4, 31: 4, 30: 3, 21: 3, 20: 2, 11: 2, 10: 1, 1: 1}
    for hp, count in expected.items():
        assert attacks.count_at(hp) == min(count, most), hp
    assert attacks.count_at(60) == most
