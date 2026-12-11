"""Listing domain class (class diagram A)."""
from dataclasses import dataclass, field
from typing import List, Optional

from .enums import ItemCondition, ListingStatus
from .photo import Photo


@dataclass
class Listing:
    listing_id: Optional[int]
    seller_id: int
    category_id: int
    title: str
    price: float
    condition: ItemCondition
    description: str = ""
    size: Optional[str] = None
    location: Optional[str] = None
    status: ListingStatus = ListingStatus.AVAILABLE
    created_at: Optional[str] = None
    photos: List[Photo] = field(default_factory=list)
    # filled by joins, for display only
    seller_name: Optional[str] = None
    category_name: Optional[str] = None

    # --- behaviour used in the sequence diagrams ---
    def is_available(self) -> bool:          # S2, S3: isAvailable()
        return self.status == ListingStatus.AVAILABLE

    def mark_as_sold(self):                  # markAsSold()
        self.status = ListingStatus.SOLD

    def add_photo(self, photo: Photo):       # S1: addPhoto()
        self.photos.append(photo)

    @property
    def cover_url(self):
        return self.photos[0].url if self.photos else None

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        keys = row.keys()
        return cls(
            listing_id=row["listing_id"],
            seller_id=row["seller_id"],
            category_id=row["category_id"],
            title=row["title"],
            description=row["description"] or "",
            price=row["price"],
            size=row["size"],
            condition=ItemCondition[row["condition"]],
            status=ListingStatus[row["status"]],
            location=row["location"],
            created_at=row["created_at"],
            seller_name=row["seller_name"] if "seller_name" in keys else None,
            category_name=row["category_name"] if "category_name" in keys else None,
        )
