from builds.catalog import ITEM_SHEETS
from sheets.character_sheet_writers import HtmlCharacterSheetWriter

if __name__ == "__main__":
    writer = HtmlCharacterSheetWriter()
    for item_sheet in ITEM_SHEETS:
        print(f"Generating {item_sheet.__name__}...")
        writer.write_item_sheet(item_sheet())
