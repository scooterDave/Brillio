import pytest

from app.pagination import PageOutOfRangeError, paginate, total_pages

ITEMS = list(range(1, 26))  # 25 items


def test_first_page():
    assert paginate(ITEMS, page=1, page_size=10) == list(range(1, 11))


def test_last_partial_page():
    assert paginate(ITEMS, page=3, page_size=10) == [21, 22, 23, 24, 25]


def test_exact_multiple_has_no_extra_page():
    assert total_pages(20, 10) == 2
    with pytest.raises(PageOutOfRangeError):
        paginate(list(range(20)), page=3, page_size=10)


def test_page_past_end_raises():
    with pytest.raises(PageOutOfRangeError):
        paginate(ITEMS, page=4, page_size=10)


def test_empty_results_allow_page_one():
    assert paginate([], page=1, page_size=10) == []
    assert total_pages(0, 10) == 0


def test_empty_results_reject_page_two():
    with pytest.raises(PageOutOfRangeError):
        paginate([], page=2, page_size=10)


def test_page_size_larger_than_total():
    assert paginate(ITEMS, page=1, page_size=100) == ITEMS
