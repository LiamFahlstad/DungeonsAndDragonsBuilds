"""What every scraper shares: fetching a page with a timeout and retries,
fetching many in parallel, and reading text out of the parsed HTML."""

import time
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import TypeVar

import requests
from bs4 import PageElement
from tqdm import tqdm

TIMEOUT_SECONDS = 30
ATTEMPTS = 3
WORKERS = 4

# A dropped connection, a stalled one, or a server error (5xx): worth
# asking again. Any other status is an answer the caller judges.
_RETRYABLE = (
    requests.exceptions.ConnectionError,
    requests.exceptions.Timeout,
    requests.exceptions.HTTPError,
)

Item = TypeVar("Item")
Result = TypeVar("Result")


def get_page(url: str) -> requests.Response:
    """GET url. A connection error, a timeout or a server error (5xx) is
    retried after 1 s, then 2 s, and raises on the last attempt. Any other
    response (200, 404, ...) is returned for the caller to judge."""
    for attempt in range(ATTEMPTS - 1):
        try:
            return _get_once(url)
        except _RETRYABLE:
            time.sleep(2**attempt)
    return _get_once(url)


def _get_once(url: str) -> requests.Response:
    response = requests.get(url, timeout=TIMEOUT_SECONDS)
    if response.status_code >= 500:
        response.raise_for_status()
    return response


def fetch_all(
    items: Iterable[Item], fetch: Callable[[Item], Result], description: str
) -> tuple[dict[Item, Result], dict[Item, Exception]]:
    """Run fetch on every item in WORKERS threads, with a progress bar.
    Returns what each item fetched, and the error of each item that failed."""
    results: dict[Item, Result] = {}
    failures: dict[Item, Exception] = {}
    with ThreadPoolExecutor(max_workers=WORKERS) as executor:
        futures = {executor.submit(fetch, item): item for item in items}
        for future in tqdm(as_completed(futures), total=len(futures), desc=description):
            item = futures[future]
            try:
                results[item] = future.result()
            except Exception as error:  # reported by the caller, item by item
                failures[item] = error
    return results, failures


def report_failures(failures: dict[Item, Exception]) -> None:
    """Print each failed item with its error, then the list of them."""
    for item, error in failures.items():
        print(f"  FAILED {item}: {error}")
    if failures:
        print(f"Failed ({len(failures)}): {', '.join(str(item) for item in failures)}")


def element_text(element: PageElement | None) -> str:
    """The element's text with its parts joined by spaces; "" for no element."""
    return element.get_text(" ", strip=True) if element else ""


def labelled_value(element: PageElement | None) -> str:
    """The text after a bold label such as 'Casting Time:', or all of the
    text when it has no colon."""
    text = element_text(element)
    return text.split(":", 1)[-1].strip() if ":" in text else text
