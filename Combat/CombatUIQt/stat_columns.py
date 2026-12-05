"""A column of the Statistics dialog (DialogsMixin._show_statistics)."""

from dataclasses import dataclass


@dataclass(frozen=True)
class StatColumn:
    """`header` over the value of the stats key `key`, or with `name`, of
    `name` in the dict under `key` (conditions_given_by_name,
    spells_cast_by_name)."""

    header: str
    key: str
    name: str | None = None

    def value(self, stats: dict) -> int:
        if self.name is None:
            return stats.get(self.key, 0)
        return stats.get(self.key, {}).get(self.name, 0)
