# Decisions

Part of the [combat effects plan](README.md).

Accepted as recommended when the user said "go ahead with plan" (2026-11-08):

1. **Spells stay JSON, features stay Python**, in one shared format.
2. **`CombatEffect` stays flat** (`roll=EffectRoll.SAVE, save_ability=...`).
3. **Several attacks from one use get a repeat count in the dialog** (built:
   the Times box).
4. **Modifiers are added automatically to rolls the simulator makes**, and
   shown as a reminder next to totals typed in from the table (Phase 3).
5. **Lasting effects are plain dicts on the combatant**, so undo and log
   replay keep working (Phase 3).

"Continue and do as you recommend" (2026-11-09) accepted Q1 and Q3 as
suggested.

6. **Spells become classes, like Features, with the JSON as the fallback when
   a spell has no class** (the user, 2026-11-09: "spells in JSON format have
   reached their limit"). This replaces Decision 1 for spells: a spell's
   rules, improved description and combat effects are Python in its class;
   the scraped JSON stays as the source of record for spells not converted
   yet. See "Spells as classes".
7. **Q12 as suggested** ("continue with plan", 2026-11-09): a converted
   class carries a hash of the record it came from, and a test lists every
   class whose record changed since, for a person to merge by hand. Built
   in S.5 (R23).
8. **Q15 as suggested** ("continue with plan", 2026-11-09):
   `SpellRules.school_note`, and "Wizard (Dunamancy)" read as Wizard plus
   that note. Built in S.4 (R25).
9. **No hand-fixing every spell yet** (the user, 2026-11-09: no okay "to fix
   all spells by hand until the proper engine/framework/support is in
   place"). Writing or correcting the combat effects of all spells one by one
   waits until the engine, framework and tooling they need exist (Phase 3's
   lasting effects and Phase 4's tooling). Until then, hand edits stay limited
   to the spells a step or a campaign needs; a sweep over all spells needs the
   user's go-ahead first.
10. **Q17: not every badge gets a record** (decided while building 3.3,
    2026-11-09, against the suggestion, for the user to overrule; R39). A
    record lasts while it says something: a tooltip, colour, duration,
    repeat save, concentration link or modifiers.
11. **Work in the main checkout and push to main** (the user, 2026-11-10,
    after 3.4: "stop this worktree and non main push stuff. I want edits
    here and to push towards main"). No `isolation: "worktree"` for any
    step, no agent branches, no parity runs that rely on a worktree; every
    step is edited in the main checkout, committed there and pushed to
    origin main. (CLAUDE.md says the same for all work.)
12. **Q40-Q45 as suggested** (the user, 2026-11-11: "start on 6.1-6.3",
    taken as accepting them, as "continue with plan" did for Decisions 7
    and 8): a modal pop-up for hits, one per Apply with a checkbox per
    (target, trigger); a row with no uses left is left out and said in the
    status line; an unknown attack kind asks; the trigger is a field on the
    row (`CombatEffect.trigger`); a declined prompt logs a GM-only line.
    Built in 6.1-6.3 (R66-R73), with the setting as one checkbox (R71).

13. **Thirty open questions as suggested** (the user, 2026-11-11: "resolve
    30 of the easier questions, choosing your suggestion"). Each says when
    it's built. **Built 2026-11-11** (R99-R105): Q7, Q8, Q13, Q23, Q27, Q34,
    Q35, Q37; the rest are answered by the decision alone or wait for what
    they name. The seven left open here were decided next (Decision 14).
    - **Q4.** A cast spell's notes all come along (Jolt to Life shows Spare
      the Dying's range). Revisit only if a row gets noisy.
    - **Q5.** Hook notes keep following the sheet's feature order. Add a
      shuffled-order test once a second hook on the same source exists.
    - **Q6.** Agonizing Blast, Empowered Evocation, Potent Cantrip and Potent
      Spellcasting become `adjust_combat_effect` hooks when a party has
      them, not before.
    - **Q7.** **Built** (R99). An `ends_conditions: tuple[str, ...]` field on `CombatEffect`,
      which the dialog applies as "take these off each target" (one
      `_remove_condition_from` per target). It gets a small step of its own
      and follows the field checklist. Lay on Hands' Poisoned, Lesser
      Restoration, Remove Curse and Calm Emotions then drop their notes.
    - **Q8.** **Built** (R100). Paladin's Smite gets `FeatureUses(1, regain_all_on="long
      rest")`, so the picker counts its free casting. This adds a use box to
      its sheet card: read the snapshot diff before regenerating. (Q36,
      Decision 14, does the same for the other free castings.)
    - **Q9.** Times still splits across targets by applying again. A
      per-target count comes only if the GM asks.
    - **Q10.** Repeated saves (Times with a saving throw) wait until a
      described effect uses one. Then it gets a test.
    - **Q13.** **Built** before this (da650afe): `is_command_line_tool`. The converter stays beside `SpellGenerator.py`, and
      `review-house-rules`' debug-print check learns that a module with a
      `__main__` block may print.
    - **Q18.** The badge shows no `source` or `caster`, since the log already
      says it. Revisit if the GM asks.
    - **Q21.** In Phase 4's tooling, the picker writes out a badge's
      modifiers as a generated note (like R14's `when`), the rubric gets a
      `modifiers` line, and Bless's hand-written sentence goes (one picker
      golden change per Bless row).
    - **Q22.** A badge typed by hand in the Custom Condition dialog gets no
      modifiers. Revisit if the GM asks.
    - **Q23.** **Built** (R101; DI-069 fixed). The encounter log's encoder uses `to_dict()` for a monster
      ability's `combat_effects` (DI-069). Fix it before the first monster
      ability gives a badge with modifiers.
    - **Q24.** Moving a mark (Hunter's Mark, Hex). When a target carrying a
      living caster's mark drops to 0 HP, a reminder says "Hanna can move
      Hunter's Mark (a Bonus Action)". A card's right-click "Move Hunter's
      Mark here" moves the record (caster, modifiers, concentration link and
      the active spell's `applied` row) and spends the Bonus Action. Its own
      small step, alongside 6.6's `DROPS_TO_ZERO`.
    - **Q25.** Hex is a variant row per ability (R15). Each "Hex" badge has
      `ExtraDamageFrom("1d6", NECROTIC)` and `D20Mode((ABILITY_CHECK,),
      DISADVANTAGE, (ability,))`; the second part is only a reminder until
      the simulator rolls ability checks. A Hex moved to a new target keeps
      its variant.
    - **Q26.** Rage's damage is `ExtraDamageOnHit` with `damage_type=None`
      (meaning the type of the hit's first part) and `AttackKind.STRENGTH`,
      which a weapon pick can tell from the weapon's ability. A Finesse
      weapon is the GM's call, through a `when`. Built with the Barbarian's
      features.
    - **Q27.** **Built** (R102). After an attack roll typed into the main window hits, the
      status line adds "+1d6 Force (Pirate's Hunter's Mark)", as the
      dialog's target rows do.
    - **Q28.** The extra damage's log line stays GM-only. If players ask,
      `public_log.py` reads it as part of the hit (kind "hit-extra").
    - **Q29.** The caster's active spell remembers the slot it was cast with
      (DI-078). A `spends_use=False` row fills its dice at that level, with
      the slot box left at "No spell slot".
    - **Q31.** Spirit Guardians keeps asking about every enemy of its
      caster. A right-click "Not in Spirit Guardians" comes only if the GM
      finds it noisy.
    - **Q32.** **Built** (R188). A cast that gives modifiers to a hand-typed badge of the same
      name takes that badge over: an `applied` row and a concentration link
      (DI-079).
    - **Q33.** Monsters dropped when the next encounter loads end their
      concentration through `_end_linked_effects` (in `encounters_mixin`).
      Built once a monster gives a party member a concentration badge in
      play.
    - **Q34.** **Built** (R103). A `targets: CombatTargets(count, upcast=1)` field (Command,
      Heroism, Tasha's Hideous Laughter, Bless, Charm Person). The dialog
      shows "Targets: 2 at level 2" next to the slot box and warns when more
      targets are picked. Until it's built, the count stays a note.
    - **Q35.** **Built** (R104). "Pick yourself as the target": the picker reads the source's
      own `target()` (`FeatureTarget.SELF`) or a `targets_self` field on the
      effect, and the dialog picks the user as the only target. A row with
      nothing to apply needs no target at all. The "pick yourself" and
      "nothing happens to the targets" sentences then go.
    - **Q37.** **Built** (R105). A third `TurnOf`, `CURRENT`, which ends when the current turn
      ends (Sentinel's Halt, Steady Aim's Speed 0).
    - **Q46.** `AtTurnStart` / `AtTurnEnd` stay as they are and are not
      rewritten as `CombatTrigger` events.
    - **Q48.** `ask_triggers` stays one checkbox. A "pop-up / buttons / off"
      combo box (`SettingInfo` choices) comes only if the buttons turn out
      noisy too.
    - **Q49.** A rider's extra damage is read into the rider row (an ASK
      row, since it has a `when`), once a fired row's damage is doubled on a
      Critical Hit (passing on `AttackOutcome.critical`). Moves and extra
      attacks stay the GM's.
    - **Q50.** A typed hit keeps asking about every rider of the attacker. A
      "Which attack hit?" choice in the pop-up comes only if it turns out
      noisy.
    - **Q53.** Hit Point maximum reductions from a monster's hit (a Wight's
      Life Drain): a Phase 6 rider row gives a badge with
      `HitPointMaximum(-amount)`, the amount being
      `AttackOutcome.damage_dealt`. The badge has no timer, and a Long Rest
      takes it off.
    - **Q55.** An `AtEnd(effect)` modifier beside `AtTurnStart` /
      `AtTurnEnd`. It is used as the record ends (by hand, timer or
      Concentration, R54), inside that step's undo, so Haste's badge gives
      its lethargy row itself.

14. **The last open questions as suggested** (the user, 2026-11-11: "fix
    them now", after Decision 13 left seven open). None is built yet. Q11
    needed no decision: S.4 did it as suggested (R24-R26).
    - **Q14.** A `Sourcebook` enum with one member per book. The scrapers
      map every scraped spelling onto it ("Forgotten Realms - Heroes of
      Faerun" and its accented twin, "Player's Handbook 2024" and "... (BR)"),
      and `SpellRules.source` becomes the enum. Done with a re-scrape, not
      in the converter.
    - **Q16.** Invisible's Advantage and Disadvantage count by default, with
      "unless it can see it" as the note the GM overrides with the mode
      buttons. Built together with DI-068, which makes the simulator see the
      Invisible condition at all.
    - **Q30.** `WhenHit` damage to an attacker (Armor of Agathys, Fire
      Shield) is a `TAKES_DAMAGE` trigger on a badge (`OnTrigger`), fired
      by `_deal_damage` from an attack, and a prompt when it depends on
      reach ("within 5 feet"). Step 6.5. *The rows' `TAKES_DAMAGE` is built
      (R112); the badge's answer is `WhenHit` (Q57, R161).*
    - **Q36.** *Not buildable as written; back in Open questions as Q56, built in R152 (Decision 18).*
      Every free casting gets its own use count, as Paladin's Smite
      does (Q8): `FeatureUses(1, regain_all_on="long rest")` per spell of
      Fey Touched and Fiendish Legacy. This changes their sheet cards, so
      read the snapshot diff before regenerating.
    - **Q38.** A weapon row adds its Weapon Mastery property's effect when
      its owner has that mastery, as `HIT` / `MISS` triggers on the row
      (Topple: a Constitution save or Prone; Vex: Advantage on the next
      attack, as a badge). Step 6.7, not Phase 5.
    - **Q39.** Reductions to damage being taken (Deflect Attacks' 1d10 + DEX
      + Monk level, Stone's Endurance's 1d12 + CON) become a reaction prompt
      (`HIT_BY`) as a hit lands on their owner. It rolls the reduction, takes
      it off the damage and spends the Reaction. Step 6.5. *Built (R110).*

15. **Every roll can be made at the table** (the user, 2026-11-11: "I want
    extra damage, just like Hunter's Mark to be 'rollable in real life' as
    well. In fact, Everything that requires some kind of roll cannot be
    purely left to the engine, but should always have the options to roll
    in real life."). Design principle 13 and Phase 8. Decision 4 still
    holds for what's left blank: a total typed at the table gets nothing
    rolled on top of it. A roll with a box of its own (a hit's extra damage)
    is a roll of its own, though, so a number typed in that box is added,
    even to a typed damage total (R117).
16. **Q58-Q61 as suggested** (the user, 2026-11-11: "continue", after 8.1-8.3,
    taken as accepting them, as Decision 12 took "start on 6.1-6.3"). Built
    in 8.4-8.7 (R120-R124): Set initiative... on a card; a roll per Times
    copy in each box; a box for a rolled Hit Point maximum and a button for
    a player's dice Hit Points at a turn's start; a guard test for new
    roll sites.
17. **A spell's badge beside the conditions it gives** (the user,
    2026-11-11: "Sometimes, for example like the 'Friends' spell, it applies
    charmed. However, I still want to read about 'Friends' as conditions.
    ... Of course, if one is deleted so is the other. ... It's more a visual
    aid than anything else."). A picked spell that gives a rules condition
    also gives a badge named after the spell, with its card; the two are
    linked, so taking either off takes the other off. *Built (R125).*
    Features too, as Q62 suggested (the user, 2026-11-11: "do as you see
    most fit"): a class, subclass, species or feat feature picked in the
    dialog, not a weapon or a monster's action. *Built (R126).*
18. **Q56 and Q65 as suggested** (the user, 2026-11-12: "Fix (implement)
    questions in combat-effects-plan.md if they're related to players in
    curse of the lich campaign and are urgent"). The two that touch the
    party at level 4 now: Thum's and Edmund's free castings (Q56) and
    Gabriel's Warding Flare (Q65). *Built (R149-R155).* Not urgent for the
    party yet, so left open: Q67 (no one has Extra Attack before level 5),
    Q66 (its own suggestion: until it comes up), Q64 (Diamond Soul is Monk
    14), Q57 (no one has Armor of Agathys or Fire Shield), Q63 (no Warlock).
19. **Q67 as suggested, Q64 otherwise** (the user, 2026-11-13: "If there
    is nothing to do. Implement some fixes to some answers that needs a
    decision. Your recommendation"). The two that come up as the party
    levels: Extra Attack at level 5 (Q67: the first suggestion, AUTO rows
    applied as their hit lands) and Kivi's Elemental Burst at Monk 6 (Q64:
    a count, `uses_spent`, in place of `CombatCost(feature)`; R158). Left
    open, with the recommendation in each: Q57 (next, when someone takes
    Armor of Agathys or Fire Shield), Q63 and Q66 (until they come up).
    *Built (R156-R160).*
20. **Q57 as recommended** (the user, 2026-11-13: "git commit and push to
    main then continue with the plan", after Decision 19 named Q57 the next
    one to build). *Built (R161-R166)*, as `WhenHit` rather than the
    suggested `OnTrigger(trigger, effect)` (R161). Q63 and Q66 stay open
    until they come up at the table.
21. **Phase 9, most critical first; Q68 as suggested** (the user,
    2026-11-25: "now start working on the plan most critical first"). The
    rank-9 steps go before 9.1's cheap content: 9.2 (Magic Resistance,
    silently wrong in most fights) first, then 9.3. Q68's always-on
    `modifiers` hook, built as `Feature.combat_modifiers` and
    `TRAIT_MODIFIERS` (R170).
22. **Q69 as suggested** (the user, 2026-11-26: "git commit and push then
    continue", with 9.3 named next and Q69 first): no action economy of
    its own; a weapon row opens at its owner's attacks per Attack action,
    and Action Surge gives back the turn's Action. *Built (R171).*
23. **Q70 as suggested, as a modifier** (the user, 2026-11-27: "yes", to
    building 9.6 on Q70's suggestion): the events that end a badge early,
    ended in the same undo step as what ended it. *Built (R177)* as an
    `EndsWhen(events)` modifier on the badge rather than a new
    `CombatCondition.ends_on` field: a badge's modifiers are already its
    record's, kept in the fight's log, so no log format changed.
24. **Q71 as suggested, potions first** (the user, 2026-11-27: "yes", to
    building 9.8 on Q71's suggestion): an item's `combat_effects()` and its
    rows in the picker, a consumable's use logged and its count left on the
    sheet. *Built (R179)*, listed among the Features rows: an "Items"
    heading of its own waits for the picker's split, as
    `effect_options.py` is at its long-file cap.
    *Changed* (the user, 2026-12-29: "yes, count potions within each
    fight"): a fight counts the consumables used up in it (`items_used`,
    one of `PLAYER_FIGHT_KEYS`), of those the sheet carries, so a potion's
    row says "1/1" and using one with none left asks first, as a spent
    feature's does. The sheet stays the record between fights: each fight
    starts from its count, and the player takes used ones off it.
25. **The subclass sweep: every feature addressed** (the user, 2026-11-27:
    "If the feature doesn't have proper support yet ... leave combat effect
    not implemented", and "make sure it's added to the combat-effect plan
    with reference to those features ... all features needs to be
    addressed in some way"). A feature the model can't fully say stays
    `None` and gets a row in the step that would close it; no partial
    rows. Tracked in 9.16.
26. **One feature changing another's effect is data, not a hook** (the
    user, 2026-11-28: "Some features are extensions or modification to a
    previous feature's combat effects. Spend some effort in designing the
    combat effect modification / adjustment to the engine in a clean well
    designed way without hacky solutions"). *Built (R180)*: Phase 10.
27. **Adjustments, second pass: the model keeps the rules, not the code**
    (the user, 2026-11-28, the same request again: "Spend some effort in
    designing the combat effect modification / adjustment to the engine in
    a clean well designed way without hacky solutions"). That the order
    features come in doesn't matter is a property of the changes (each
    decides from the row as its phase found it), not of sorting by name;
    how two SET changes clash is each change's own (`conflicts`,
    `describe`), not a special case in `adjusted`; "another way to use
    it" is a variant row next to the source's, never a change made in
    place; "no action" and "no Concentration" are values of their own, not
    the absence of one. *Built (R181)*: Phase 10's "Second pass".
28. **A skipped Reaction leaves nothing behind** (the user, 2026-12-17:
    "For skipped reactions, I don't need them to be logged ... If I skip
    the reaction you don't have to do anything in particular. Also for
    reaction, double check that there is always an option to skip them").
    Q45's GM-only "didn't use" line stays for other declined rows (Hill's
    Tumble, Relentless Endurance), not for one that takes a Reaction; and
    a Reaction is never applied without asking. *Built (R191)*.
