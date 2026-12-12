"""
APPLICATION TIER - Accounts module (Increment 1)   Owner: Yassine
FR1 register and log in, FR2 view/update profile, FR3 log out (handled in routes).
NFR1: passwords are hashed with Werkzeug, never stored in plain text.

Uses the REPOSITORY pattern: all data access goes through UserRepository.
"""
import re

from werkzeug.security import check_password_hash, generate_password_hash

from app.models import User
from app.repositories import UserRepository

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
MIN_PASSWORD_LENGTH = 6


class AuthError(Exception):
    """Raised with a message the user can read."""


class AuthService:
    def __init__(self, users=None):
        self.users = users or UserRepository()

    # ---------- FR1: register ----------
    def register(self, username, email, password, city=""):
        username, email, city = username.strip(), email.strip().lower(), city.strip()
        self._validate(username, email, password)
        if self.users.find_by_email(email):
            raise AuthError("An account with this email already exists.")
        if self.users.find_by_username(username):
            raise AuthError("This username is already taken.")
        user = User(
            user_id=None,
            username=username,
            email=email,
            password_hash=generate_password_hash(password),   # NFR1
            city=city or None,
        )
        return self.users.save(user)

    # ---------- FR1: log in ----------
    def authenticate(self, email, password):
        user = self.users.find_by_email(email.strip())
        if user is None or not check_password_hash(user.password_hash, password):
            raise AuthError("Wrong email or password.")
        if user.is_suspended:
            raise AuthError("This account is suspended.")
        return user

    # ---------- FR2: view / update profile ----------
    def get_user(self, user_id):
        return self.users.find_by_id(user_id)

    def update_profile(self, user_id, username, email, city,
                       current_password="", new_password=""):
        user = self.users.find_by_id(user_id)
        if user is None:
            raise AuthError("User not found.")
        username, email, city = username.strip(), email.strip().lower(), city.strip()
        self._validate(username, email, password=None)

        other = self.users.find_by_email(email)
        if other and other.user_id != user.user_id:
            raise AuthError("An account with this email already exists.")
        other = self.users.find_by_username(username)
        if other and other.user_id != user.user_id:
            raise AuthError("This username is already taken.")

        if new_password:
            if not check_password_hash(user.password_hash, current_password):
                raise AuthError("Your current password is not correct.")
            self._validate_password(new_password)
            user.password_hash = generate_password_hash(new_password)   # NFR1

        user.username, user.email, user.city = username, email, city or None
        return self.users.save(user)

    # ---------- validation ----------
    def _validate(self, username, email, password):
        if len(username) < 3:
            raise AuthError("Username must have at least 3 characters.")
        if not EMAIL_RE.match(email):
            raise AuthError("Please enter a valid email address.")
        if password is not None:
            self._validate_password(password)

    @staticmethod
    def _validate_password(password):
        if len(password) < MIN_PASSWORD_LENGTH:
            raise AuthError(f"Password must have at least {MIN_PASSWORD_LENGTH} characters.")
