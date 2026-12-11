"""Category domain class (class diagram A)."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Category:
    category_id: Optional[int]
    name: str
    parent_id: Optional[int] = None

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(row["category_id"], row["name"], row["parent_id"])
