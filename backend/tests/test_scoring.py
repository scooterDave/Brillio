from datetime import date, timedelta

import pytest

from app.scoring import RECENCY_WINDOW_DAYS, budget_score, recency_score, score_listing, sort_key
from conftest import TODAY, make_listing


def test_budget_score_is_one_at_exact_budget():
    assert budget_score(500000, 500000) == 1.0


def test_budget_score_is_symmetric_over_and_under():
    assert budget_score(400000, 500000) == pytest.approx(budget_score(600000, 500000)) == pytest.approx(0.8)


def test_budget_score_floors_at_zero():
    assert budget_score(2_000_000, 500000) == 0.0


def test_recency_score_today_is_one():
    assert recency_score(TODAY, TODAY) == 1.0


def test_recency_score_hits_zero_at_window_and_stays_there():
    assert recency_score(TODAY - timedelta(days=RECENCY_WINDOW_DAYS), TODAY) == 0.0
    assert recency_score(TODAY - timedelta(days=1000), TODAY) == 0.0


def test_future_dated_listing_counts_as_today():
    assert recency_score(TODAY + timedelta(days=10), TODAY) == 1.0


def test_score_combines_weights():
    listing = make_listing(price=400000, listedDate=(TODAY - timedelta(days=90)).isoformat())
    score, budget, recency = score_listing(listing, target_budget=500000, today=TODAY)
    # 0.7 * 0.8 + 0.3 * 0.5 = 0.71
    assert (score, budget, recency) == (71.0, 0.8, 0.5)


def test_score_without_budget_is_recency_only():
    listing = make_listing(listedDate=(TODAY - timedelta(days=90)).isoformat())
    assert score_listing(listing, target_budget=None, today=TODAY) == (50.0, None, 0.5)


def test_tied_scores_break_by_newest_then_cheapest_then_key():
    older = make_listing(id="a", listedDate="2026-11-01", price=100)
    newer_pricey = make_listing(id="b", listedDate="2026-12-01", price=900)
    newer_cheap = make_listing(id="c", listedDate="2026-12-01", price=100)
    same_as_c_other_feed = make_listing(id="c", source="MLS_B", listedDate="2026-12-01", price=100)
    rows = [older, newer_pricey, same_as_c_other_feed, newer_cheap]
    rows.sort(key=lambda listing: sort_key(50.0, listing))
    assert [r.key for r in rows] == ["MLS_A:c", "MLS_B:c", "MLS_A:b", "MLS_A:a"]
