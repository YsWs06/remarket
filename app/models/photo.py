"""Photo domain class (class diagram A)."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class Photo:
    photo_id: Optional[int]
    listing_id: int
    url: str

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(row["photo_id"], row["listing_id"], row["url"])
