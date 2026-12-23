"""The generic item improvements: ones that change any Item (its name, description,
GP value, homebrew flag), as opposed to a weapon's or an armor's own
(content.items.weapons / Armor Improvements)."""

from typing import Optional

from engine.items.item import Item, ItemImprovement


class SetItemName(ItemImprovement[Item]):
    """Overrides the item's display name."""

    def __init__(self, name: str):
        self.name = name

    def apply(self, item: Item, /) -> None:
        item.name = self.name


class AddItemDescription(ItemImprovement[Item]):
    """Appends text to the item's description."""

    def __init__(self, text: str):
        self.text = text

    def apply(self, item: Item, /) -> None:
        item.description_text = (
            f"{item.description_text}\n{self.text}"
            if item.description_text
            else self.text
        )


class SetItemDescription(ItemImprovement[Item]):
    """Overrides (replaces, rather than appends to) the item's description."""

    def __init__(self, text: str):
        self.text = text

    def apply(self, item: Item, /) -> None:
        item.description_text = self.text


class SetItemValue(ItemImprovement[Item]):
    """Overrides the item's GP value. Pass None to mark it unpriced (e.g. a
    unique magic item that no longer has a standard market price)."""

    def __init__(self, value: Optional[float]):
        self.value = value

    def apply(self, item: Item, /) -> None:
        item.value = self.value


class SetItemHomebrew(ItemImprovement[Item]):
    """Flags the item as homebrew (or, with is_homebrew=False, as official)."""

    def __init__(self, is_homebrew: bool = True):
        self.is_homebrew = is_homebrew

    def apply(self, item: Item, /) -> None:
        item.is_homebrew = self.is_homebrew


class Reskin(ItemImprovement[Item]):
    """Convenience bundle for the common case of rebranding a base item as a
    new named variant: overrides its name and (when given) its description,
    unsets its GP value (it's no longer standard equipment), and flags it as
    homebrew. Equivalent to combining SetItemName, SetItemDescription,
    SetItemValue(None), and SetItemHomebrew(). Without a description the
    base item keeps its own."""

    def __init__(
        self, name: str, description: str | None = None, is_homebrew: bool = True
    ):
        self.name = name
        self.description = description
        self.is_homebrew = is_homebrew

    def apply(self, item: Item, /) -> None:
        SetItemName(self.name).apply(item)
        if self.description is not None:
            SetItemDescription(self.description).apply(item)
        SetItemValue(None).apply(item)
        SetItemHomebrew(self.is_homebrew).apply(item)
