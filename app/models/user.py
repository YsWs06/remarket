"""User domain class (class diagram A)."""
from dataclasses import dataclass
from typing import Optional


@dataclass
class User:
    user_id: Optional[int]
    username: str
    email: str
    password_hash: str
    city: Optional[str] = None
    is_suspended: bool = False

    @classmethod
    def from_row(cls, row):
        if row is None:
            return None
        return cls(
            user_id=row["user_id"],
            username=row["username"],
            email=row["email"],
            password_hash=row["password_hash"],
            city=row["city"],
            is_suspended=bool(row["is_suspended"]),
        )
