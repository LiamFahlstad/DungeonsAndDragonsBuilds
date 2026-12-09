"""What a gate says about a rule the simulator checks: it holds, it doesn't,
or it holds if the GM says so, with the question to ask them."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Judged:
    """Whether a gate holds. A gate that holds with an `ask` holds only if
    the GM says so: `ask` is the question ("the effect is magical")."""

    holds: bool
    ask: str = ""

    def __post_init__(self):
        if self.ask and not self.holds:
            raise ValueError(f"A gate that doesn't hold asks nothing: {self.ask!r}")


# The gate doesn't hold: whatever it guards doesn't count.
RULED_OUT = Judged(False)
