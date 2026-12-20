"""The actions a fight logs, one per change the GM makes to a combatant."""

from enum import Enum


class Action(str, Enum):
    HEAL = "heal"
    DAMAGE = "damage"
    ADD_CONDITION = "add_condition"
    REMOVE_CONDITION = "remove_condition"
    ADD_SPELL_SLOT = "add_spell_slot"
    REMOVE_SPELL_SLOT = "remove_spell_slot"
    # A Warlock's Pact Magic slots, a pool apart from the spell slots.
    ADD_PACT_SLOT = "add_pact_slot"
    REMOVE_PACT_SLOT = "remove_pact_slot"
    CAST_SPELL = "cast_spell"
    ENABLE_FEATURE = "enable_feature"
    DEATH_SAVE_FAIL = "death_save_fail"
    DEATH_SAVE_SUCCESS = "death_save_success"
    ADD_TEMP_HP = "add_temp_hp"
    REGAIN_FEATURE_CHARGE = "regain_feature_charge"
    REVIVE = "revive"
    # Hit Points lost without damage, as an effect that raised the Hit Point
    # maximum ends (Aid): {"hp_delta": -3, "reason": "Aid", "target_name": ...}.
    LOSE_HIT_POINTS = "lose_hit_points"
    # A Druid taking on a Wild Shape form ({"form": "Brown Bear"}) or
    # leaving it (combat/fight/wild_shape.py).
    WILD_SHAPE = "wild_shape"
    LEAVE_WILD_SHAPE = "leave_wild_shape"
    # A player's summons coming out or leaving the fight (combat/fight/summoning.py),
    # logged on their owner with {"source": "feature:Drake Companion",
    # "choice": ..., "slot": ..., "names": [...]}; a summon made before the
    # fight adds "before_combat": True, one replaced by another
    # "replaced": True. What paid for it is logged on its own, as before.
    SUMMON = "summon"
    DISMISS = "dismiss"
