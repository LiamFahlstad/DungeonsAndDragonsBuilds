"""Loading a build into the Character Creator's window keeps its subclass
starter arguments (DI-144).

tests/creator/test_roundtrip.py checks Loader -> CodeGen without the window.
This goes through the window: apply_spec fills the editors, to_spec reads
them back. A build whose subclass takes more than `skills` (every Monk
subclass, for its unarmed_strike ability) once came back with the editors'
defaults, because apply_spec looked the subclass up by the dropdown's display
text instead of its registry key.
"""

import inspect
import os

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

from builds.character_creator.loader import load_build_file  # noqa: E402
from builds.character_creator.ui import CreatorApp  # noqa: E402
from tests._combat_ui import qapp  # noqa: E402
from tests._snapshot_helpers import ALL_BUILDS  # noqa: E402

NOT_REPRODUCED = {
    "Y2024_Rogue_ShadowMonk_KagenVoidstep": (
        "the Loader doesn't know RogueCustomStarterClassArgs (it guesses Fighter)"
    ),
}


def _builds_with_starter_args():
    for name, build in ALL_BUILDS.items():
        spec, _warnings = load_build_file(inspect.getfile(build))
        if not spec.starter_args_extra:
            continue
        marks = []
        if name in NOT_REPRODUCED:
            marks.append(pytest.mark.xfail(strict=True, reason=NOT_REPRODUCED[name]))
        yield pytest.param(name, marks=marks, id=name)


@pytest.fixture(scope="module")
def creator() -> CreatorApp:
    qapp()
    return CreatorApp()


@pytest.mark.parametrize("name", list(_builds_with_starter_args()))
def test_loading_a_build_keeps_its_starter_args(name: str, creator: CreatorApp):
    spec, _warnings = load_build_file(inspect.getfile(ALL_BUILDS[name]))
    creator.apply_spec(spec)
    read_back, _problems = creator.to_spec()
    assert read_back.starter_args_extra == spec.starter_args_extra
