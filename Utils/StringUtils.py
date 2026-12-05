from Core.Rules import MAX_LEVEL


def wrap_text(description: str, max_sentence_length: int, html: bool = False) -> str:
    """
    Wraps text so that no line exceeds max_sentence_length.
    Breaks at the last space before the limit when possible,
    otherwise forces a hard split.
    """
    if max_sentence_length <= 0:
        raise ValueError("max_sentence_length must be > 0")

    parts = description.split("\n")
    new_parts = []

    for line in parts:
        while len(line) > max_sentence_length:
            last_space = line.rfind(" ", 0, max_sentence_length)
            if last_space == -1:
                last_space = max_sentence_length

            new_parts.append(line[:last_space])
            line = line[last_space:].lstrip()

        new_parts.append(line)

    return "\n".join(new_parts)


def compress_level_progression(
    level_to_value: dict, max_level: int = MAX_LEVEL
) -> list[tuple[str, str]]:
    """Collapse a level->value mapping into compact (level range, value)
    pairs, merging consecutive levels that share the same value into one
    range - e.g. {1: "1d6", 2: "1d6", 3: "1d6", 4: "1d6", 5: "1d8", ...}
    becomes [("1-4", "1d6"), ("5-...", "1d8"), ...]. Used to show a
    feature's full level progression (e.g. a martial arts die stepping up)
    in a compact strip rather than one row per level.
    """
    levels = sorted(level for level in level_to_value if 1 <= level <= max_level)
    ranges: list[list] = []
    for level in levels:
        value = str(level_to_value[level])
        if ranges and ranges[-1][2] == value and ranges[-1][1] == level - 1:
            ranges[-1][1] = level
        else:
            ranges.append([level, level, value])
    return [
        (str(start) if start == end else f"{start}-{end}", value)
        for start, end, value in ranges
    ]
