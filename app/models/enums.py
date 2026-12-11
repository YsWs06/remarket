"""Enumerations from class diagram A."""
from enum import Enum


class ItemCondition(Enum):
    # NFR9: a clear scale for the condition of items
    NEW_WITH_TAG = "New with tag"
    VERY_GOOD = "Very good"
    GOOD = "Good"
    SATISFACTORY = "Satisfactory"

    @property
    def label(self):
        return self.value


class ListingStatus(Enum):
    AVAILABLE = "Available"
    SOLD = "Sold"
    REMOVED = "Removed"

    @property
    def label(self):
        return self.value
