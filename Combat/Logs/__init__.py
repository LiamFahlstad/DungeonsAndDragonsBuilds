"""The campaign's log files on disk, without Qt.

- files: reading and writing a log safely (one rename, a clear error for a
  broken file).
- encounter_log: one encounter's log: setting it up, how far its fight got,
  and starting it over.
- player_log: the party's journal of encounters, rests and the stretches
  between them, which points to the encounter logs.

Replaying a fight from its log is Combat/Fight/'s (log.py, rebuild.py).
"""
