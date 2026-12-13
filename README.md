# ReMarket

An online marketplace for second-hand, unused and new items, starting with clothing.
Mini-project for **Software Design & Architecture** at HIDE.

## How to run

You need **Python 3.9 or newer**.

```bash
# 1. Go into the project folder
cd remarket

# 2. (Recommended) create a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux

# 3. Install the dependencies
pip install -r requirements.txt

# 4. Start the app
python run.py
```

Then open **http://127.0.0.1:5000** in your browser.
The SQLite database (`database/remarket.db`) and the default categories are created automatically on first run.

## Architecture: 3-tier (layered)

```
remarket/
├── run.py                      entry point
├── app/
│   ├── __init__.py             application factory (create_app)
│   ├── config.py               settings
│   ├── templates/  static/     PRESENTATION TIER  (HTML pages, CSS)
│   ├── routes/                 APPLICATION TIER   controllers (one blueprint per module)
│   ├── services/               APPLICATION TIER   business logic
│   ├── repositories/           DATA TIER          all SQL access + search filter strategies
│   ├── models/                 domain classes from the class diagram + ListingFactory
│   ├── database.py             DATA TIER          connection manager
│   └── schema.sql              database tables
└── database/remarket.db        SQLite file (created on first run)
```

Requests always flow **routes → services → repositories → database**. No layer skips another.

## Technologies

| Layer | Technology | Why |
|---|---|---|
| Language | Python 3 | Simple and readable; known by the whole team |
| Web framework | Flask | Lightweight, lets us organise the code in our own layers |
| Pages | Jinja2 templates + HTML/CSS | Built into Flask, no separate frontend build needed |
| Database | SQLite | No server to install; a single file, enough for a prototype |
| Security | Werkzeug password hashing | Ships with Flask; satisfies NFR1 |
| Font | Poppins (bundled in `app/static/fonts`, SIL Open Font License) | Rounded modern headings; bundled so the app works offline |
| Version control | Git + GitHub | NFR16 |

## Demo accounts

On first run the app adds 3 sample users and 13 clothing listings (2 of them sold). Their photos are real second-hand photos from the public-domain [Clothing dataset](https://github.com/alexeygrigorev/clothing-dataset) (CC0). All demo accounts use the password **remarket123**.

| User | Email | City |
|---|---|---|
| amira | amira@remarket.tn | Tunis |
| youssef | youssef@remarket.tn | Sousse |
| lina | lina@remarket.tn | Sfax |

**Themes:** the app has two themes, bright (burgundy & white, the default) and burgundy (dark). Users switch with the **Theme** button in the top bar; the choice is remembered in their browser.

To start again from a clean demo, stop the app, delete the `database` folder and run `python run.py` again.

## Design patterns

| Pattern | Code to quote | Problem it solves |
|---|---|---|
| **Singleton** | `app/database.py`, class `Database` (lines 18-37: `__new__` and `get_instance`) | One database manager shared by the whole application; no other code opens SQLite |
| **Factory** | `app/models/listing_factory.py`, class `ListingFactory` (`from_form`, `fields_from_form`, `from_row`) | One place that builds `Listing` objects, whether from a form (publish/edit) or from a database row |
| **Repository** | `app/repositories/listing_repository.py` (e.g. `search()`, lines 46-55) and the other repositories | All SQL in one class per entity; services work with objects (`Listing`, `User`) instead of queries |
| **Strategy** | `app/repositories/filters.py` (interface `FilterStrategy`, concrete filters below it) + `app/services/search_service.py` (`build_filters()`, lines 20-45) | Each search filter is an interchangeable class; the repository applies them without knowing which ones; a new filter = one new class |

## Implemented requirements

The prototype implements FR1-FR10 (Increments 1-3 of the product).

| Increment | Requirement | Files | Owner |
|---|---|---|---|
| 1 - Accounts | FR1 register / log in, FR2 profile, FR3 log out | `services/auth_service.py`, `routes/auth.py`, `templates/auth/` | Yassine |
| 2 - Listings | FR4 publish, FR5 edit / delete own listings, FR6 mark as sold / available again, FR7 categories | `services/listing_service.py`, `routes/listings.py`, `templates/listings/form.html`, `my_listings.html` | Mohamed |
| 3 - Discovery | FR8 browse + listing details, FR9 keyword search, FR10 filters (category, price, condition, location) | `services/search_service.py`, `repositories/filters.py`, `routes/main.py`, `templates/index.html`, `templates/listings/detail.html` | Yassine |
| Security | NFR1 passwords hashed with Werkzeug | `services/auth_service.py` | Yassine |

Logging in is required to sell, edit or open the profile; only a listing's owner can edit, delete or change its status. Guests can browse, search and view details.

Not implemented in this prototype: FR11-FR20 (messaging, offers, wishlist, business profiles, administration).
