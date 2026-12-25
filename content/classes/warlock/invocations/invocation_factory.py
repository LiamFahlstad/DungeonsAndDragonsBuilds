import json

# The most words a paragraph's name has ("Necrotic or Radiant Damage").
_HEADING_MAX_WORDS = 6


def inject_newline(text: str) -> str:
    """The scraped text with each named paragraph on lines of its own: the
    name, ending in a colon, then the paragraph. The scrape marks a name
    with " . " after it ("...damage rolls. Repeatable . You can gain..."),
    the name being the words since the sentence before. A " . " after more
    words than a name has is a full stop after a link ("...or Venomous
    Snake . Additionally"), as is the space before a comma ("Imp ,")."""
    pieces = text.replace(" ,", ",").split(" . ")
    result = pieces[0]
    for piece in pieces[1:]:
        before, full_stop, name = result.rpartition(". ")
        if len(name.split()) > _HEADING_MAX_WORDS:
            result = f"{result}. {piece}"
            continue
        start = f"{before}.\n" if full_stop else ""
        result = f"{start}{name}:\n{piece}"
    return result


class Invocation:
    """Invocation object that wraps JSON invocation data."""

    def __init__(
        self,
        invocation_data: dict,
    ):
        self._data = invocation_data

    @property
    def name(self) -> str:
        return self._data["name"]

    @property
    def level(self):
        return self._data.get("level")

    @property
    def prerequisite(self):
        return self._data.get("prerequisite")

    @property
    def description(self) -> str:
        return inject_newline(self._data["description"])

    @property
    def source(self):
        return self._data.get("source")

    def to_dict(self):
        """Return a full dict copy of invocation data."""
        return self._data.copy()

    def __repr__(self):
        return f"<Invocation {self.name!r}, level {self.level}>"


class InvocationFactory:
    """Factory that loads a invocation JSON file and creates Invocation objects."""

    json_path = "content/classes/warlock/invocations/invocations.json"
    _cache = None

    @classmethod
    def _load_json(cls):
        if cls._cache is None:
            with open(cls.json_path, "r", encoding="utf-8") as f:
                cls._cache = json.load(f)
        return cls._cache

    @classmethod
    def create(
        cls,
        invocation_name: str,
    ) -> Invocation:
        """Create a Invocation object from the name."""
        data = cls._load_json()

        if invocation_name not in data:
            raise ValueError(f"Invocation '{invocation_name}' not found in JSON file.")

        return Invocation(
            invocation_data=data[invocation_name],
        )

    @classmethod
    def all_invocations(cls):
        """Return all Invocation objects."""
        data = cls._load_json()
        return [Invocation(info) for info in data.values()]

    @classmethod
    def invocation_names(cls):
        """Return a list of invocation names."""
        return list(cls._load_json().keys())


if __name__ == "__main__":
    # Example usage
    fireball = InvocationFactory.create("Armor of Shadows")
    print(f"Description: {fireball.description}")
