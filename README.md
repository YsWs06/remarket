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
│   ├── services/               APPLICATION TIER   business logic + filter strategies
│   ├── repositories/           DATA TIER          all SQL access
│   ├── models/                 domain classes from the class diagram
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
| Version control | Git + GitHub | NFR16 |

## Design patterns

| Pattern | Where | Problem it solves |
|---|---|---|
| **Repository** | `app/repositories/*.py` | Keeps all SQL in one place per entity; services work with objects, not queries |
| **Strategy** | `app/services/filters.py` | Each search filter (keyword, category, price, condition, location) is an interchangeable class; adding a filter means adding a class |
| **Singleton** | `app/database.py` | One database manager shared by the whole application |

## Implemented requirements

| Increment | Requirements | Status |
|---|---|---|
| 1 – Accounts | FR1 register/log in, FR2 profile, FR3 log out | in progress |
| 2 – Listings | FR4 publish, FR5 edit/delete, FR6 mark as sold, FR7 categories | in progress |
| 3 – Discovery | FR8 browse, FR9 keyword search, FR10 filters | in progress |

Not implemented in this prototype: FR11–FR20 (messaging, offers, wishlist, business profiles, administration).
