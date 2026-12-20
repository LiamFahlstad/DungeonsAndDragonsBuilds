"""The campaign's log files on disk, without Qt.

- files: reading and writing a log safely (one rename, a clear error for a
  broken file).
- player_log: the party's journal of encounters, rests and the stretches
  between them, which points to the encounter logs.
- combatant_origin: how a log says where a non-player combatant comes from.

The bottom of combat/: it imports none of combat/'s packages. One
encounter's log (setting it up, how far its fight got, starting it over) and
replaying a fight from it are combat/fight/'s (encounter_log.py, log.py,
rebuild.py), since they need the fight.
"""
