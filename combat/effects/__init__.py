"""Lasting effects in a fight, without Qt, so the UI and the tests share them.

- active_effects: the record. Each combatant's lasting effects are one list,
  char["active_effects"]; the combat window (combat/combat_ui_qt/) calls in here
  to add, end and tick them.
- modifiers: the modifiers on a combatant and what gives each; always_on:
  those it has all the time.
- What the modifiers make of things: roll_plans (attack rolls and saving
  throws), hits (Critical Hits, extra damage), armor_class, stats_in_use
  (Hit Point maximum, speeds, size) and defenses (damage and conditions).
- triggers, damage_firings, hit_badges: what a turn, a hit, damage or a save
  sets off; outcomes: what happened, which those answer; firings: what the
  window asks the GM and shows when something fires.
- Small shared pieces: ability_scores, judged, roll_modes, sight, sides."""
