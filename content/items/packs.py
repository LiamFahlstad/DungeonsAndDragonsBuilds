from content.items import gear


class Pack:
    def get_items(self) -> list[tuple[gear.Item, int]]:
        raise NotImplementedError("Subclasses must implement get_items method.")


class DungeoneersPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Backpack(), 1),
            (gear.Caltrops(), 1),
            (gear.Crowbar(), 1),
            (gear.FlasksOfOil(), 2),
            (gear.Rations(), 10),
            (gear.Rope(), 1),
            (gear.Tinderbox(), 1),
            (gear.Torch(), 10),
            (gear.Waterskin(), 1),
        ]


class EntertainersPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Backpack(), 1),
            (gear.Bedroll(), 1),
            (gear.Bell(), 1),
            (gear.BullseyeLantern(), 1),
            (gear.Costume(), 3),
            (gear.Mirror(), 1),
            (gear.FlasksOfOil(), 8),
            (gear.Rations(), 9),
            (gear.Tinderbox(), 1),
            (gear.Waterskin(), 1),
        ]


class BurglarsPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Backpack(), 1),
            (gear.BallBearings(), 1),
            (gear.Bell(), 1),
            (gear.Candle(), 10),
            (gear.Crowbar(), 1),
            (gear.HoodedLantern(), 1),
            (gear.FlasksOfOil(), 7),
            (gear.Rations(), 5),
            (gear.Rope(), 1),
            (gear.Tinderbox(), 1),
            (gear.Waterskin(), 1),
        ]


class DiplomatsPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Chest(), 1),
            (gear.FineClothes(), 1),
            (gear.Ink(), 1),
            (gear.InkPen(), 5),
            (gear.Lamp(), 1),
            (gear.MapOrScrollCase(), 2),
            (gear.FlasksOfOil(), 4),
            (gear.Paper(), 5),
            (gear.Parchment(), 5),
            (gear.Perfume(), 1),
            (gear.Tinderbox(), 1),
        ]


class ExplorersPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Backpack(), 1),
            (gear.Bedroll(), 1),
            (gear.FlasksOfOil(), 2),
            (gear.Rations(), 10),
            (gear.Rope(), 1),
            (gear.Tinderbox(), 1),
            (gear.Torch(), 10),
            (gear.Waterskin(), 1),
        ]


class PriestsPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Backpack(), 1),
            (gear.Blanket(), 1),
            (gear.HolyWater(), 1),
            (gear.Lamp(), 1),
            (gear.Rations(), 7),
            (gear.Robe(), 1),
            (gear.Tinderbox(), 1),
        ]


class ScholarsPack(Pack):
    def get_items(self) -> list[tuple[gear.Item, int]]:
        return [
            (gear.Backpack(), 1),
            (gear.Book(), 1),
            (gear.Ink(), 1),
            (gear.InkPen(), 1),
            (gear.Lamp(), 1),
            (gear.FlasksOfOil(), 10),
            (gear.Parchment(), 10),
            (gear.Tinderbox(), 1),
        ]
