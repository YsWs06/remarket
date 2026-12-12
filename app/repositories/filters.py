"""
DATA TIER - search filters.
Design pattern: STRATEGY  (FR9 search by keyword, FR10 filters)

Problem: users can combine many filters (keyword, category, price, condition,
location), and more may be added later. Putting all of them in one big
if/else inside the repository would make it hard to read and to extend.

Solution: every filter is a separate class implementing the same interface
(FilterStrategy). The search service (application tier) picks the strategies
the user asked for, and the repository applies them without knowing which
ones they are. The filters live in the data tier because each one produces
a SQL condition: no SQL leaves the data tier.
Adding a new filter = adding one new class (Open/Closed principle).
"""
from abc import ABC, abstractmethod


class FilterStrategy(ABC):
    @abstractmethod
    def clause(self) -> str:
        """SQL condition with ? placeholders."""

    @abstractmethod
    def params(self) -> list:
        """Values for the placeholders."""


class KeywordFilter(FilterStrategy):
    def __init__(self, keyword):
        self.pattern = f"%{keyword.strip()}%"

    def clause(self):
        return "(l.title LIKE ? OR l.description LIKE ?)"

    def params(self):
        return [self.pattern, self.pattern]


class CategoryFilter(FilterStrategy):
    def __init__(self, category_ids):
        self.category_ids = list(category_ids)   # a category + its sub-categories

    def clause(self):
        marks = ", ".join("?" for _ in self.category_ids)
        return f"l.category_id IN ({marks})"

    def params(self):
        return self.category_ids


class PriceRangeFilter(FilterStrategy):
    def __init__(self, min_price=None, max_price=None):
        self.min_price = min_price
        self.max_price = max_price

    def clause(self):
        parts = []
        if self.min_price is not None:
            parts.append("l.price >= ?")
        if self.max_price is not None:
            parts.append("l.price <= ?")
        return " AND ".join(parts) or "1 = 1"

    def params(self):
        return [p for p in (self.min_price, self.max_price) if p is not None]


class ConditionFilter(FilterStrategy):
    def __init__(self, condition):
        self.condition = condition        # an ItemCondition

    def clause(self):
        return "l.condition = ?"

    def params(self):
        return [self.condition.name]


class LocationFilter(FilterStrategy):
    def __init__(self, location):
        self.pattern = f"%{location.strip()}%"

    def clause(self):
        return "l.location LIKE ?"

    def params(self):
        return [self.pattern]
