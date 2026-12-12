# ReMarket architecture

ReMarket follows a **3-tier (layered) architecture**: presentation, application and data.
The three tiers live inside **one Flask application**. Flask renders the pages itself, so there is
no separate frontend app; the tiers are separated in the code, by folder.

**Rule:** pages → routes → services → repositories → database. A layer only talks to the layer
directly below it, and no layer skips another. No SQL exists outside the data tier.

## Technologies

| Tier | Language | Framework / tool |
|---|---|---|
| Presentation (frontend) | HTML, CSS | Jinja2 templates (rendered by Flask) |
| Application (backend) | Python 3 | Flask |
| Data | SQL | SQLite (file-based relational database) |
| Security | Python | Werkzeug password hashing (NFR1) |
| Running & tooling | — | Flask development server, pip, Git + GitHub, web browser |

## The three tiers in the code

| Tier | Folder | Role |
|---|---|---|
| **Presentation** | `app/templates/`, `app/static/` | Pages and forms the user sees: homepage with search and filters, listing details, sell form, my listings, login, register, profile |
| **Application** | `app/routes/` (controllers) | Receive HTTP requests, check login, call a service, choose the page to show |
| | `app/services/` (business logic) | Rules of the app: validation, password hashing, owner-only changes, choosing search filters |
| **Data** | `app/repositories/` | All database access (Repository pattern) + search filter strategies (Strategy pattern) |
| | `app/database.py` | Single database manager (Singleton pattern) |
| | `database/remarket.db` | SQLite file holding users, categories, listings and photos |

`app/models/` holds the domain classes from class diagram A (User, Listing, Photo, Category and the
ItemCondition / ListingStatus enums) and `ListingFactory`, which builds Listing objects (Factory pattern).
They are shared by the application and data tiers: the listing service builds listings from forms
with the factory, and the listing repository rebuilds them from database rows with it.

## Component diagram

```mermaid
flowchart TB
    subgraph P["Presentation tier"]
        AP["Auth pages<br/>(register, login, profile)"]
        LP["Listing pages<br/>(sell form, my listings, details)"]
        BP["Browse page<br/>(search + filters)"]
    end
    subgraph A["Application tier"]
        AC["AuthController"]
        LC["ListingController"]
        MC["MainController"]
        AS["AuthService"]
        LS["ListingService"]
        SS["SearchService"]
    end
    subgraph D["Data tier"]
        UR["UserRepository"]
        LR["ListingRepository"]
        PR["PhotoRepository"]
        CR["CategoryRepository"]
        FS["Filter strategies"]
        DB[("SQLite database")]
    end
    AP --> AC --> AS --> UR
    LP --> LC --> LS
    BP --> MC --> SS
    LS --> LR & PR & CR
    SS --> LR & CR & FS
    UR & LR & PR & CR --> DB
```

| Component | File |
|---|---|
| AuthController | `app/routes/auth.py` |
| ListingController | `app/routes/listings.py` |
| MainController | `app/routes/main.py` |
| AuthService | `app/services/auth_service.py` |
| ListingService | `app/services/listing_service.py` |
| SearchService | `app/services/search_service.py` |
| User / Listing / Photo / Category repositories | `app/repositories/*_repository.py` |
| Filter strategies | `app/repositories/filters.py` |

## Deployment diagram

```mermaid
flowchart LR
    subgraph U["«device» User's computer or phone"]
        BR["Web browser"]
    end
    subgraph S["«device» Server"]
        subgraph E["«execution environment» Python 3"]
            APP["Flask application<br/>(3 tiers)"]
        end
        DBF[("«artifact» remarket.db<br/>SQLite file")]
        UP["«artifact» uploaded photos<br/>app/static/uploads"]
    end
    BR -- "HTTP" --> APP
    APP --> DBF
    APP --> UP
```

For the prototype, the server is the developer's own computer (http://127.0.0.1:5000).

## How a request flows through the tiers

**Example 1, logging in (FR1):**
1. *Presentation:* the user fills in the login form and submits it.
2. *Application:* `AuthController.login()` receives the request and calls `AuthService.authenticate()`, which checks the hashed password.
3. *Data:* `UserRepository.find_by_email()` runs the SQL query and returns a `User` object.
4. Back up: the service returns the user, the controller saves it in the session and shows the homepage.

**Example 2, searching with filters (FR9, FR10):**
1. *Presentation:* the user types "jeans" and picks a condition on the homepage.
2. *Application:* `MainController.index()` calls `SearchService.search()`, which builds a list of filter strategies.
3. *Data:* `ListingRepository.search()` applies the strategies and returns the matching listings.
4. Back up: the controller renders the homepage with the results.

## Why this architecture

- **Separation of concerns:** pages, rules and data access can be changed independently.
- **Maintainability (NFR15):** code is split by tier and by module (accounts, listings, discovery).
- **Replaceable parts:** the SQLite database could be replaced (e.g. by PostgreSQL) by changing only the data tier; the pages could be replaced by a separate frontend without touching the business logic.
- **Simple for a prototype:** one application to install and run, no separate frontend build.

See also: `README.md` (how to run, implemented requirements) and `PATTERNS.md` (the four design patterns).
