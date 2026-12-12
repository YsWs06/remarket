# Design patterns in ReMarket

ReMarket implements three design patterns: **Singleton**, **Repository** and **Strategy**.
Each one is in the code; this file shows where, why, and an excerpt of each.

| Pattern | Type | File(s) | Requirement it serves |
|---|---|---|---|
| Singleton | Creational | `app/database.py` | Data tier: one shared database access point |
| Repository | Architectural / data access | `app/repositories/*_repository.py` | NFR15 code split into parts, 3-tier architecture |
| Strategy | Behavioral | `app/repositories/filters.py` + `app/services/search_service.py` | FR9 keyword search, FR10 filters |

---

## 1. Singleton — `app/database.py`

**Problem.** Every repository needs to reach the same SQLite database. If each created its own
connection settings, the configuration would be duplicated and access could become inconsistent.

**Solution.** The `Database` class allows only **one instance** for the whole application.
Creating it a second time returns the same object. Repositories get it with `Database.get_instance()`.

```python
class Database:
    _instance = None              # the one and only instance
    _lock = threading.Lock()      # makes creation thread-safe

    def __new__(cls, db_path=None):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    instance = super().__new__(cls)
                    instance._db_path = db_path
                    instance._local = threading.local()
                    cls._instance = instance
        return cls._instance

    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            raise RuntimeError("Database not initialised. Call Database(path) first.")
        return cls._instance
```

**Where it is used.** Created once in `app/__init__.py` (`create_app`), then every repository
calls `Database.get_instance()`.

**Visible in the app?** No. It works behind the scenes.

---

## 2. Repository — `app/repositories/`

**Problem.** If SQL queries were written inside the business logic or the pages, the logic would be
mixed with database details, the same queries would be repeated, and changing the database
(e.g. SQLite → PostgreSQL) would mean editing the whole application.

**Solution.** One repository class per entity of the class diagram holds **all** the SQL for that
entity and returns domain objects (`User`, `Listing`, `Photo`, `Category`).
Services work with objects and never write SQL.

| Repository | Entity |
|---|---|
| `user_repository.py` → `UserRepository` | User |
| `listing_repository.py` → `ListingRepository` | Listing |
| `photo_repository.py` → `PhotoRepository` | Photo |
| `category_repository.py` → `CategoryRepository` | Category |

```python
class UserRepository:
    def __init__(self):
        self.db = Database.get_instance()

    def find_by_email(self, email):
        row = self.db.get_connection().execute(
            "SELECT * FROM users WHERE email = ?", (email.lower(),)
        ).fetchone()
        return User.from_row(row)
```

**How a service uses it** (`app/services/auth_service.py`): no SQL, only method calls.

```python
user = self.users.find_by_email(email.strip())
if user is None or not check_password_hash(user.password_hash, password):
    raise AuthError("Wrong email or password.")
```

**Visible in the app?** Indirectly: a listing you publish appears on the homepage, in search results
and in "My listings", because every page gets its data through the same repositories.

---

## 3. Strategy — `app/repositories/filters.py`

**Problem.** Users can combine many search filters (keyword, category, price, condition, location),
and more may be added later (e.g. size). One big `if/else` block building the query would be hard to
read and to extend.

**Solution.** Every filter is a separate class implementing the same interface, `FilterStrategy`.
The search service picks the filters the user asked for; the repository applies them **without
knowing which ones they are**. Adding a new filter = adding one new class (Open/Closed principle).

**The interface and one concrete strategy:**

```python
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
```

The five concrete strategies: `KeywordFilter`, `CategoryFilter`, `PriceRangeFilter`,
`ConditionFilter`, `LocationFilter`.

**Choosing the strategies** (`app/services/search_service.py`):

```python
def build_filters(self, args):
    filters = []
    keyword = args.get("q", "").strip()                    # FR9
    if keyword:
        filters.append(KeywordFilter(keyword))
    ...
    location = args.get("location", "").strip()           # FR10
    if location:
        filters.append(LocationFilter(location))
    return filters
```

**Applying them without knowing which ones** (`app/repositories/listing_repository.py`):

```python
def search(self, filters=None):
    clauses = ["l.status = ?"]
    params = [ListingStatus.AVAILABLE.name]
    for f in filters or []:
        clauses.append(f.clause())
        params.extend(f.params())
    ...
```

**Visible in the app?** Yes. On the homepage, search "jeans" and then choose a condition, a price
range or a city. Each choice adds one strategy object, and they combine. The address bar shows them:
`/?q=jeans&condition=GOOD&max=50&location=sfax` = 4 strategies applied together.
