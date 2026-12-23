"""An attack roll checked against its target without the combat window
(combat/fight/attacks.py, Notes/active/combat-ui-refactor-plan.md step 5.3).

Expected values are the 2024 rules' (Rules Glossary, Attack Rolls): a total
that equals or exceeds the target's AC hits; a natural 20 always hits and
is a Critical Hit, a natural 1 always misses; and an attack roll that hits
a Paralyzed creature is a Critical Hit if the attacker is within 5 feet."""

from combat.arena.arena import ArenaSettings
from combat.fight.attack_rolls import AttackRoll
from combat.fight.attacks import check_attack
from combat.fight.fight import Fight
from rules.creatures import CreatureSize


def _creature(name: str, at=(1, 1), **keys) -> dict:
    return {
        "name": name,
        "hp": 20,
        "max_hp": 20,
        "ac": 15,
        "conditions": [],
        "size": CreatureSize.MEDIUM,
        "position": list(at),
        **keys,
    }


def test_a_total_that_meets_the_ac_hits():
    fighter, ogre = _creature("Fighter"), _creature("Ogre", (2, 1))
    fight = Fight(characters=[fighter, ogre])
    assert check_attack(fight, ogre, AttackRoll(total=15), fighter).hit is True
    assert check_attack(fight, ogre, AttackRoll(total=14), fighter).hit is False


def test_naturals_hit_and_miss_whatever_the_ac():
    fighter, ogre = _creature("Fighter"), _creature("Ogre", (2, 1), ac=30)
    fight = Fight(characters=[fighter, ogre])
    twenty = check_attack(fight, ogre, AttackRoll(natural=20), fighter)
    assert twenty.hit is True and twenty.critical
    assert check_attack(fight, ogre, AttackRoll(natural=1), fighter).hit is False


def test_no_ac_cant_be_checked():
    fighter, blob = _creature("Fighter"), _creature("Blob", (2, 1), ac=None)
    check = check_attack(
        Fight(characters=[fighter, blob]), blob, AttackRoll(total=12), fighter
    )
    assert check.hit is None and check.armor is None


def test_paralyzed_within_5_feet_is_a_critical_hit():
    fighter = _creature("Fighter")
    near = _creature("Ogre", (2, 1), conditions=["Paralyzed"])
    far = _creature("Troll", (6, 1), conditions=["Paralyzed"])
    fight = Fight(
        characters=[fighter, near, far], arena_settings=ArenaSettings(in_use=True)
    )
    assert check_attack(fight, near, AttackRoll(total=16), fighter).critical
    assert not check_attack(fight, far, AttackRoll(total=16), fighter).critical


def test_a_miss_adds_no_notes_of_a_hit():
    # A hit on a Paralyzed creature notes the Critical Hit it may be (with
    # the map not in use, the distance isn't known); a miss notes nothing.
    fighter = _creature("Fighter")
    paralyzed = _creature("Ogre", (2, 1), conditions=["Paralyzed"])
    fight = Fight(characters=[fighter, paralyzed])
    notes = ("Advantage",)
    hit = check_attack(fight, paralyzed, AttackRoll(total=18), fighter, notes)
    assert len(hit.notes) > len(notes)
    miss = check_attack(fight, paralyzed, AttackRoll(total=3), fighter, notes)
    assert miss.notes == notes and not miss.critical
