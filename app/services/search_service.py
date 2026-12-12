"""
APPLICATION TIER - Discovery module (Increment 3)   Owner: Yassine
FR8 browse available listings, FR9 keyword search, FR10 filters.

STRATEGY pattern in use: this service turns the user's search inputs into a
list of FilterStrategy objects (defined in the data tier, app/repositories/filters.py).
ListingRepository.search() applies them without knowing which filters they are.
"""
from app.models import ItemCondition
from app.repositories import CategoryRepository, ListingRepository
from app.repositories.filters import (CategoryFilter, ConditionFilter, KeywordFilter,
                                  LocationFilter, PriceRangeFilter)


class SearchService:
    def __init__(self):
        self.listings = ListingRepository()
        self.categories = CategoryRepository()

    def build_filters(self, args):
        """Choose the strategies from the query string (?q=&category=&min=&max=&condition=&location=)."""
        filters = []

        keyword = args.get("q", "").strip()                         # FR9
        if keyword:
            filters.append(KeywordFilter(keyword))

        category_id = _to_int(args.get("category"))                 # FR10
        if category_id and self.categories.find_by_id(category_id):
            ids = [category_id] + self.categories.find_children_ids(category_id)
            filters.append(CategoryFilter(ids))

        min_price, max_price = _to_float(args.get("min")), _to_float(args.get("max"))
        if min_price is not None or max_price is not None:
            filters.append(PriceRangeFilter(min_price, max_price))

        condition = args.get("condition", "")
        if condition in ItemCondition.__members__:
            filters.append(ConditionFilter(ItemCondition[condition]))

        location = args.get("location", "").strip()
        if location:
            filters.append(LocationFilter(location))

        return filters

    def search(self, args):                                          # FR8 + FR9 + FR10
        filters = self.build_filters(args)
        return self.listings.search(filters), len(filters) > 0

    def get_categories(self):
        return self.categories.find_all()


def _to_int(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _to_float(value):
    try:
        number = float(value)
        return number if number >= 0 else None
    except (TypeError, ValueError):
        return None
