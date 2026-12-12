"""Listing domain class (class diagram A). Built by ListingFactory."""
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
