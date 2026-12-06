"""Relevance scoring: how close the price is to the budget, and how new the listing is.

score = 100 * (BUDGET_WEIGHT * budget_score + RECENCY_WEIGHT * recency_score)

Both parts are in [0, 1]. Without a targetBudget the score is recency only.
"""

from datetime import date
from typing import Optional

from .models import Listing

BUDGET_WEIGHT = 0.7
RECENCY_WEIGHT = 0.3
RECENCY_WINDOW_DAYS = 180


def budget_score(price: float, target_budget: float) -> float:
    """1.0 at exactly the budget, falling linearly to 0.0 at 100% away (over or under)."""
    distance = abs(price - target_budget) / target_budget
    return max(0.0, 1.0 - distance)


def recency_score(listed_date: date, today: date) -> float:
    """1.0 if listed today, falling linearly to 0.0 at RECENCY_WINDOW_DAYS old.

    Future-dated listings are treated as listed today.
    """
    days_old = max(0, (today - listed_date).days)
    return max(0.0, 1.0 - days_old / RECENCY_WINDOW_DAYS)


def score_listing(listing: Listing, target_budget: Optional[float], today: date) -> tuple[float, Optional[float], float]:
    """Returns (score, budget_part, recency_part), all rounded for display."""
    recency = recency_score(listing.listed_date, today)
    if target_budget is None:
        budget = None
        total = recency
    else:
        budget = budget_score(listing.price, target_budget)
        total = BUDGET_WEIGHT * budget + RECENCY_WEIGHT * recency
    return (
        round(total * 100, 2),
        None if budget is None else round(budget, 4),
        round(recency, 4),
    )


def sort_key(score: float, listing: Listing) -> tuple:
    """Highest score first; ties broken by newest, then cheapest, then key, so page order is stable."""
    return (-score, -listing.listed_date.toordinal(), listing.price, listing.key)
