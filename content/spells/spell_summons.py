"""What summon spells summon: the factories that make a spell's SummonSpec
(engine/spells/summons.py). Notes/summon-framework-plan.md, Appendix A,
lists which spells get one and in which step.

A summoning spell's class (content/spells/spell_classes) overrides
Spell.summons() and calls its factory here, as a feature overrides
Feature.summons. (This used to be a SPELL_SUMMONS table keyed by spell name,
which Spell.summons() looked up; the base spell types moved to Model, which
can't import content, so the class says it itself. Notes/spell-identity-
plan.md, step 2.)

    class SummonBeast(ClassSpell):
        def summons(
            self, character: CharacterView, slot_level: int
        ) -> list[SummonSpec]:
            return [bestial_spirit(self.spell_casting_ability)]

A factory takes the casting ability of the spell it summons for (the
`spell_casting_ability` it was granted with, or None), not the character:
the spec's `build`, `choices` and `count` already get the character when
they run, but which ability a spell is cast with belongs to that copy of the
spell, not to the character (a Wizard/Cleric can have Animate Dead through
either), and a spirit's attack bonus and save DC use it.
"""

from typing import Callable

from rules.abilities import Ability
from engine.spells.summons import SummonSpec

SpellSummonFactory = Callable[[Ability | None], SummonSpec]
