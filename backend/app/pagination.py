import math
from typing import TypeVar

T = TypeVar("T")


class PageOutOfRangeError(ValueError):
    pass


def total_pages(total: int, page_size: int) -> int:
    return math.ceil(total / page_size)


def paginate(items: list[T], page: int, page_size: int) -> list[T]:
    """Returns one page of `items` (pages start at 1).

    Asking for a page past the last one is an error rather than an empty list,
    so the client can tell "you went too far" apart from "nothing matched".
    An empty result set has no pages, so page 1 of it is allowed and empty.
    """
    pages = total_pages(len(items), page_size)
    if page > max(pages, 1):
        raise PageOutOfRangeError(f"page {page} is out of range; there are {pages} page(s)")
    start = (page - 1) * page_size
    return items[start : start + page_size]
