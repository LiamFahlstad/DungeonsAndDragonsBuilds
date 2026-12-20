"""The Custom Effect picker's rows: what a combatant can use, each as an
EffectOption saying what it fills in on the form. Qt-free.

- effect_options: the categories the picker shows, and the rows an
  Opportunity Attack or a kept area starts with picked
- spell_rows, feature_rows, monster_rows, weapon_rows: each source's rows
- described: the row of a CombatEffect; effect_text: an effect read from
  rules text; row_line, row_notes: what a row says
- costs: the slots and actions a row costs; pick_ranges: how far it reaches
- trigger_rows: the rows a trigger fires, as combat/lasting_effects/triggers.py
  asks them"""
