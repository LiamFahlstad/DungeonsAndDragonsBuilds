"""The repo root, for tests that read files by path. A test takes it from
here rather than from its own __file__, so the test can move to another
folder of tests/ without pointing somewhere else."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
