"""Every registered build renders, and its sheet shows what the character has.

This replaces the page-hash snapshots (test_build_snapshots.py's
test_build_sheets_unchanged). Instead of comparing each page with its last
output, these checks work out from the built Character what the sheet must
hold, and look for it in the rendered HTML:

- the pages: the character page, the full sheet, one features page per level
  that grants a feature or spell, the fighting styles page and the items page
  when there is something to put on them;
- a card for every feature (by name and origin label), fighting style,
  invocation and spell, on the page it belongs on and on the full sheet;
- nav links that lead to pages of the sheet, and a nav on every page that
  names every page.

What a card says, and the sheet's look, are not checked here.
"""

import os
import posixpath
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

import pytest

from engine.character.character import Character
from engine.features.feature import Feature
from sheets.character_sheet_writers import get_output_folder
from engine.features.feature_labels import feature_label
from sheets.feature_cards import render_feature_description
from tests._builds import BUILD_PARAMS, build
from tests._snapshot_helpers import CapturingSheetWriter

CHARACTER_PAGE = "character.html"
FULL_SHEET_PAGE = "full_character_sheet.html"
FIGHTING_STYLES_PAGE = "fighting_styles.html"
ITEMS_PAGE = "items.html"


def level_page(level: int) -> str:
    """The features page of a (class-relative) grant level."""
    return f"features/level_{level:02d}.html"


# ── Reading a page ───────────────────────────────────────────────────────────


@dataclass(frozen=True)
class CardHeader:
    """A card's name and its origin label ("Fighter Level 3"). A fighting
    style's card has no origin."""

    name: str
    origin: str | None


@dataclass(frozen=True)
class ParsedPage:
    """What the checks read from one page. `upgrade_labels` are the labels of
    extension blocks nested in a card ("Monk Level 3: Hand of Harm")."""

    card_headers: tuple[CardHeader, ...]
    upgrade_labels: tuple[str, ...]
    spell_names: tuple[str, ...]
    links: tuple[str, ...]
    nav_links: tuple[str, ...]


VOID_ELEMENTS = frozenset(
    {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta"}
    | {"source", "track", "wbr"}
)


@dataclass
class _OpenElement:
    tag: str
    classes: frozenset[str]
    own_text: list[str] = field(default_factory=list)

    def text(self) -> str:
        """The element's own text, without its child elements' text (a spell
        name without its Concentration chip)."""
        return "".join(self.own_text).strip()


class _PageParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.card_headers: list[CardHeader] = []
        self.upgrade_labels: list[str] = []
        self.spell_names: list[str] = []
        self.links: list[str] = []
        self.nav_links: list[str] = []
        self._open: list[_OpenElement] = []
        self._card_name: str | None = None
        self._card_origin: str | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = frozenset((attributes.get("class") or "").split())
        if tag == "a" and attributes.get("href") is not None:
            href = attributes["href"] or ""
            self.links.append(href)
            if self._inside("page-nav"):
                self.nav_links.append(href)
        if tag not in VOID_ELEMENTS:
            self._open.append(_OpenElement(tag, classes))

    def handle_data(self, data: str) -> None:
        if self._open:
            self._open[-1].own_text.append(data)

    def handle_endtag(self, tag: str) -> None:
        while self._open:
            element = self._open.pop()
            self._closed(element)
            if element.tag == tag:
                return

    def _inside(self, css_class: str) -> bool:
        return any(css_class in element.classes for element in self._open)

    def _closed(self, element: _OpenElement) -> None:
        if "feature-name" in element.classes:
            self._card_name = element.text()
        elif "feature-origin" in element.classes:
            self._card_origin = element.text()
        elif "feature-header" in element.classes:
            if self._card_name is not None:
                self.card_headers.append(CardHeader(self._card_name, self._card_origin))
            self._card_name = None
            self._card_origin = None
        elif "feature-upgrade-label" in element.classes:
            self.upgrade_labels.append(element.text())
        elif "spell-name" in element.classes:
            self.spell_names.append(element.text())


def parse_page(html: str) -> ParsedPage:
    parser = _PageParser()
    parser.feed(html)
    parser.close()
    return ParsedPage(
        card_headers=tuple(parser.card_headers),
        upgrade_labels=tuple(parser.upgrade_labels),
        spell_names=tuple(parser.spell_names),
        links=tuple(parser.links),
        nav_links=tuple(parser.nav_links),
    )


# ── Rendering a build ────────────────────────────────────────────────────────


@dataclass(frozen=True)
class RenderedSheet:
    character: Character
    pages: dict[str, ParsedPage]

    def page(self, path: str) -> ParsedPage:
        """The page at `path`, failing the check when the sheet has none."""
        assert path in self.pages, f"the sheet has no {path}"
        return self.pages[path]


def render(name: str, tmp_root: Path) -> RenderedSheet:
    """The build registered as `name`, validated, and its sheet rendered in
    memory. The writer only makes its (empty) folders under `tmp_root`."""
    data = build(name)
    output_folder = tmp_root / os.path.basename(get_output_folder(data))
    writer = CapturingSheetWriter(output_folder)
    writer.write_character_sheet(data, output_folder=str(output_folder))
    pages = {
        page: parse_page(content.decode("utf-8"))
        for page, content in writer.pages.items()
    }
    return RenderedSheet(character=data.validate(), pages=pages)


@pytest.fixture(scope="module", params=BUILD_PARAMS)
def sheet(
    request: pytest.FixtureRequest, tmp_path_factory: pytest.TempPathFactory
) -> RenderedSheet:
    """Every build's sheet, rendered once for all the checks below. A
    module-scoped parameter makes pytest run a build's checks together, so
    each xdist worker renders the builds it gets once."""
    return render(request.param, tmp_path_factory.mktemp("sheets"))


# ── What the character has ───────────────────────────────────────────────────


def has_card(feature: Feature, character: Character) -> bool:
    """A feature with no description (a bookkeeping one such as "Fighter
    Proficiencies") gets no card: write_character_sheet keeps only the
    features render_feature_description gives a body
    (sheets/character_sheet_writers.py, `text_features`), and
    write_feature_card skips the rest."""
    return render_feature_description(feature, character) is not None


def features_with_cards(character: Character) -> list[Feature]:
    """The features with a card of their own on the sheet, extensions not
    included."""
    return [
        feature
        for feature in character.top_level_features()
        if has_card(feature, character)
    ]


def extensions_with_cards(character: Character) -> list[Feature]:
    """Every extension granted (an extension's own extensions too) that has a
    description."""
    found: list[Feature] = []

    def collect_below(feature: Feature) -> None:
        for extension in character.extensions_of(feature):
            if has_card(extension, character):
                found.append(extension)
            collect_below(extension)

    for feature in character.top_level_features():
        collect_below(feature)
    return found


def granted_level(feature: Feature, character: Character) -> int:
    """The class-relative level the feature was granted at: Fighter 3 /
    Wizard 2's first Wizard features are level 1."""
    return character.stamp_of(feature).level


def has_items_page(character: Character) -> bool:
    """Whether the character has gear, a weapon or a tool to list. Without
    one the Items page is left out (CharacterSheetWriters.write_character_sheet,
    `has_items_page`)."""
    carries_gear = any(
        entry.armors or entry.weapons or entry.items or entry.gold
        for entry in character.equipment_entries
    )
    return carries_gear or bool(character.weapons or character.tool_proficiencies())


def expected_pages(character: Character) -> set[str]:
    levels = {granted_level(f, character) for f in features_with_cards(character)}
    levels |= {granted_level(f, character) for f in extensions_with_cards(character)}
    levels |= {spell.grant_level for spell in character.spells}
    pages = {CHARACTER_PAGE, FULL_SHEET_PAGE, *(level_page(n) for n in levels)}
    if character.fighting_styles:
        pages.add(FIGHTING_STYLES_PAGE)
    if has_items_page(character):
        pages.add(ITEMS_PAGE)
    return pages


def card_of(feature: Feature, character: Character) -> CardHeader:
    return CardHeader(feature.name, feature_label(feature, character))


def upgrade_label_of(feature: Feature, character: Character) -> str:
    """An extension nested in its parent's card is labelled "<origin>: <name>"."""
    return f"{feature_label(feature, character)}: {feature.name}"


def is_shown_on(feature: Feature, character: Character, page: ParsedPage) -> bool:
    """Whether an extension is on `page`, as a card of its own or nested in
    its parent's card."""
    return (
        card_of(feature, character) in page.card_headers
        or upgrade_label_of(feature, character) in page.upgrade_labels
    )


def missing(expected: Counter, actual: Counter) -> list:
    """The expected entries `actual` has fewer of than `expected`."""
    return sorted((expected - actual).elements(), key=str)


def features_pages(sheet: RenderedSheet) -> list[ParsedPage]:
    return [page for path, page in sheet.pages.items() if path.startswith("features/")]


# ── Pages ────────────────────────────────────────────────────────────────────


def test_sheet_has_a_page_for_every_level_with_features_or_spells(
    sheet: RenderedSheet,
):
    assert set(sheet.pages) == expected_pages(sheet.character)


def test_nav_links_lead_to_pages_of_the_sheet(sheet: RenderedSheet):
    broken = []
    for path, page in sheet.pages.items():
        for href in page.links:
            target = urlsplit(href)
            if target.scheme or target.netloc or not target.path:
                continue  # a link off the sheet, or an anchor on the same page
            resolved = posixpath.normpath(
                posixpath.join(posixpath.dirname(path), target.path)
            )
            if resolved not in sheet.pages:
                broken.append(f"{path}: {href}")
    assert broken == []


def test_every_page_nav_names_every_other_page(sheet: RenderedSheet):
    for path, page in sheet.pages.items():
        targets = {
            posixpath.normpath(posixpath.join(posixpath.dirname(path), href))
            for href in page.nav_links
        }
        assert targets == set(sheet.pages) - {path}, path


# ── Feature cards ────────────────────────────────────────────────────────────


def test_every_feature_has_a_card_on_its_level_page(sheet: RenderedSheet):
    character = sheet.character
    expected_by_page: dict[str, Counter] = {}
    for feature in features_with_cards(character):
        page = level_page(granted_level(feature, character))
        expected_by_page.setdefault(page, Counter())[card_of(feature, character)] += 1
    for path, expected in expected_by_page.items():
        actual = Counter(sheet.page(path).card_headers)
        assert missing(expected, actual) == [], path


def test_every_extension_is_shown_on_a_features_page(sheet: RenderedSheet):
    character = sheet.character
    pages = features_pages(sheet)
    not_shown = [
        upgrade_label_of(extension, character)
        for extension in extensions_with_cards(character)
        if not any(is_shown_on(extension, character, page) for page in pages)
    ]
    assert not_shown == []


def test_full_sheet_shows_every_feature(sheet: RenderedSheet):
    character = sheet.character
    full_sheet = sheet.page(FULL_SHEET_PAGE)
    expected = Counter(card_of(f, character) for f in features_with_cards(character))
    assert missing(expected, Counter(full_sheet.card_headers)) == []
    not_shown = [
        upgrade_label_of(extension, character)
        for extension in extensions_with_cards(character)
        if not is_shown_on(extension, character, full_sheet)
    ]
    assert not_shown == []


def test_every_fighting_style_has_a_card(sheet: RenderedSheet):
    styles = sheet.character.fighting_styles
    if not styles:
        return
    expected = Counter(style.name for style in styles)
    for path in (FIGHTING_STYLES_PAGE, FULL_SHEET_PAGE):
        names = Counter(card.name for card in sheet.page(path).card_headers)
        assert missing(expected, names) == [], path


def test_every_invocation_has_a_card(sheet: RenderedSheet):
    expected = Counter(sheet.character.invocations)
    for path in (CHARACTER_PAGE, FULL_SHEET_PAGE):
        names = Counter(card.name for card in sheet.page(path).card_headers)
        assert missing(expected, names) == [], path


# ── Spell cards ──────────────────────────────────────────────────────────────


def test_every_spell_has_a_card_on_its_level_page(sheet: RenderedSheet):
    expected_by_page: dict[str, Counter] = {}
    for spell in sheet.character.spells:
        page = level_page(spell.grant_level)
        expected_by_page.setdefault(page, Counter())[spell.name] += 1
    for path, expected in expected_by_page.items():
        actual = Counter(sheet.page(path).spell_names)
        assert missing(expected, actual) == [], path


def test_full_sheet_shows_every_spell(sheet: RenderedSheet):
    expected = Counter(spell.name for spell in sheet.character.spells)
    actual = Counter(sheet.page(FULL_SHEET_PAGE).spell_names)
    assert missing(expected, actual) == []
