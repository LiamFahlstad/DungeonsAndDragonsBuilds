"""What a fight is before it starts, without Qt: the campaigns, their
encounters config, the party's allies and how hard an encounter is.

- config: a campaign's encounters.py format (CampaignSpec, PartySpec,
  EncounterSpec, CombatantSpec) and its checks.
- campaign: a campaign made from its config, with its log folders.
- scenario: one encounter of a campaign (CombatScenario).
- campaigns: the registry of every campaign and its scenarios.
- party_allies: the party's allies, carried from fight to fight.
- difficulty: an encounter's difficulty by the 2024 rules.
- basic_stat_blocks: small stat blocks the tests and old encounters fight
  with.
"""
