from character_content.items import items


class Pack:
    def get_items(self) -> list[tuple[items.Item, int]]:
        raise NotImplementedError("Subclasses must implement get_items method.")


class DungeoneersPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Backpack(), 1),
            (items.Caltrops(), 1),
            (items.Crowbar(), 1),
            (items.FlasksOfOil(), 2),
            (items.Rations(), 10),
            (items.Rope(), 1),
            (items.Tinderbox(), 1),
            (items.Torch(), 10),
            (items.Waterskin(), 1),
        ]


class EntertainersPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Backpack(), 1),
            (items.Bedroll(), 1),
            (items.Bell(), 1),
            (items.BullseyeLantern(), 1),
            (items.Costume(), 3),
            (items.Mirror(), 1),
            (items.FlasksOfOil(), 8),
            (items.Rations(), 9),
            (items.Tinderbox(), 1),
            (items.Waterskin(), 1),
        ]


class BurglarsPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Backpack(), 1),
            (items.BallBearings(), 1),
            (items.Bell(), 1),
            (items.Candle(), 10),
            (items.Crowbar(), 1),
            (items.HoodedLantern(), 1),
            (items.FlasksOfOil(), 7),
            (items.Rations(), 5),
            (items.Rope(), 1),
            (items.Tinderbox(), 1),
            (items.Waterskin(), 1),
        ]


class DiplomatsPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Chest(), 1),
            (items.FineClothes(), 1),
            (items.Ink(), 1),
            (items.InkPen(), 5),
            (items.Lamp(), 1),
            (items.MapOrScrollCase(), 2),
            (items.FlasksOfOil(), 4),
            (items.Paper(), 5),
            (items.Parchment(), 5),
            (items.Perfume(), 1),
            (items.Tinderbox(), 1),
        ]


class ExplorersPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Backpack(), 1),
            (items.Bedroll(), 1),
            (items.FlasksOfOil(), 2),
            (items.Rations(), 10),
            (items.Rope(), 1),
            (items.Tinderbox(), 1),
            (items.Torch(), 10),
            (items.Waterskin(), 1),
        ]


class PriestsPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Backpack(), 1),
            (items.Blanket(), 1),
            (items.HolyWater(), 1),
            (items.Lamp(), 1),
            (items.Rations(), 7),
            (items.Robe(), 1),
            (items.Tinderbox(), 1),
        ]


class ScholarsPack(Pack):
    def get_items(self) -> list[tuple[items.Item, int]]:
        return [
            (items.Backpack(), 1),
            (items.Book(), 1),
            (items.Ink(), 1),
            (items.InkPen(), 1),
            (items.Lamp(), 1),
            (items.FlasksOfOil(), 10),
            (items.Parchment(), 10),
            (items.Tinderbox(), 1),
        ]
