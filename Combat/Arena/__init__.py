"""The battle map, without Qt, so the combat window and the tests share it.

- geometry: cells, the grid's shape and the distance rules (RULES).
- arena: the map's settings, where each combatant is and what it covers,
  and how far apart two creatures are.
- terrain: what a cell is besides the grid: ground, height, light and an
  object on it.
- maps: an encounter's painted map file and where its combatants start.
- placement: where a token may stand, and where new ones go.
- speeds: the speeds a creature has, which it moves by, flying and falling.
- movement: how a creature may move: past whom, through what, at what cost
  and how far it can still go this turn.
- walking: where a creature can end a move, the way it goes and its cost.
- reach: a creature's reach, and the Opportunity Attacks and Reactive
  Strikes a walk sets off.
- grapples: who holds whom, and where a dragged creature ends up.
- pushes: where a push or a pull leaves a creature.
- ranges: an attack's reach and range on the map, and what they impose.
- areas: areas of effect, what cells each covers aimed at a cell.
- lasting: areas that stay on the map, held by an active spell.
- cover: the cover a target has from the map, and where areas stop.
- senses: what a creature sees, by light, obscurement and its senses.
"""
