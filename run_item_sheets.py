import importlib
import inspect
import pkgutil

import builds.item_sheets
from presentation.character_sheet_writers import HtmlCharacterSheetWriter

if __name__ == "__main__":
    writer = HtmlCharacterSheetWriter()
    for module_info in pkgutil.iter_modules(
        builds.item_sheets.__path__, prefix=f"{builds.item_sheets.__name__}."
    ):
        if module_info.name.rpartition(".")[2].startswith("_"):
            continue
        module = importlib.import_module(module_info.name)
        for attr_name, attr_value in inspect.getmembers(module, inspect.isfunction):
            if attr_name.endswith("_item_sheet"):
                print(f"Generating {attr_name}...")
                writer.write_item_sheet(attr_value())
