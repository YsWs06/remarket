"""
Demo data: added on first run when the database has no users,
so the demo opens on a full marketplace. Goes through the repositories
like the rest of the application. Photos are real second-hand clothing
photos from the public-domain (CC0) Clothing dataset by Alexey Grigorev
(github.com/alexeygrigorev/clothing-dataset), stored in app/static/demo/.
"""
from werkzeug.security import generate_password_hash

from app.models import ItemCondition, Listing, ListingStatus, Photo, User
from app.repositories import (CategoryRepository, ListingRepository,
                              PhotoRepository, UserRepository)

DEMO_PASSWORD = "remarket123"

DEMO_USERS = [
    ("amira", "amira@remarket.tn", "Tunis"),
    ("youssef", "youssef@remarket.tn", "Sousse"),
    ("lina", "lina@remarket.tn", "Sfax"),
]

# (seller, category, title, description, price, size, condition, location, photo, sold)
DEMO_LISTINGS = [
    ("amira", "Clothing - Women", "Dark denim shirt", "Classic dark denim shirt, worn a few times. No stains or tears.", 45, "M", "VERY_GOOD", "Tunis", "denim-shirt", False),
    ("amira", "Clothing - Women", "Red summer dress", "Light red dress, perfect for summer evenings. Tags still on.", 70, "S", "NEW_WITH_TAG", "Tunis", "red-dress", False),
    ("amira", "Clothing - Women", "Floral midi skirt", "Flowy skirt with a blue rose print, elastic waist.", 30, "M", "GOOD", "La Marsa", "floral-skirt", False),
    ("amira", "Accessories", "Knitted bobble hat", "Warm hand-knitted hat in brown tones.", 25, None, "VERY_GOOD", "Tunis", "bobble-hat", True),
    ("youssef", "Clothing - Men", "White cotton T-shirt", "Basic white tee, 100% cotton. Never worn.", 18, "L", "NEW_WITH_TAG", "Sousse", "white-tshirt", False),
    ("youssef", "Clothing - Men", "Black slim trousers", "Slim fit black trousers, slightly faded.", 40, "32", "GOOD", "Sousse", "black-trousers", False),
    ("youssef", "Clothing - Men", "Beige spring jacket", "Light beige jacket, lined. Great for spring and autumn.", 80, "L", "VERY_GOOD", "Monastir", "beige-jacket", False),
    ("youssef", "Shoes", "White canvas sneakers", "Comfortable white canvas sneakers, cleaned and ready to wear.", 55, "43", "SATISFACTORY", "Sousse", "sneakers", False),
    ("youssef", "Clothing - Men", "Striped long-sleeve sweater", "Black and beige striped sweater.", 35, "M", "GOOD", "Sousse", "striped-sweater", True),
    ("lina", "Shoes", "Brown leather shoes", "Brown leather lace-up shoes, polished and ready to wear.", 90, "42", "VERY_GOOD", "Sfax", "leather-shoes", False),
    ("lina", "Clothing - Kids", "Kids blue T-shirt", "Blue printed T-shirt for kids aged 6 to 8.", 12, "6-8 years", "GOOD", "Sfax", "kids-tshirt", False),
    ("lina", "Clothing - Kids", "Girls yellow dress", "Bright yellow dress for girls aged 4 to 5. Never worn.", 28, "4-5 years", "NEW_WITH_TAG", "Sfax", "kids-dress", False),
    ("lina", "Clothing - Women", "Blue mom jeans", "High-waisted blue jeans, relaxed fit.", 38, "38", "SATISFACTORY", "Sfax", "blue-jeans", False),
]


def seed_demo_data():
    users_repo = UserRepository()
    if users_repo.count() > 0:          # only on an empty database
        return

    users = {}
    for username, email, city in DEMO_USERS:
        users[username] = users_repo.save(
            User(None, username, email, generate_password_hash(DEMO_PASSWORD), city)
        )

    categories = {c.name: c.category_id for c in CategoryRepository().find_all()}
    listings_repo, photos_repo = ListingRepository(), PhotoRepository()
    for (seller, category, title, desc, price, size, condition,
         location, photo, sold) in DEMO_LISTINGS:
        listing = listings_repo.save(Listing(
            listing_id=None,
            seller_id=users[seller].user_id,
            category_id=categories[category],
            title=title,
            description=desc,
            price=float(price),
            size=size,
            condition=ItemCondition[condition],
            location=location,
            status=ListingStatus.SOLD if sold else ListingStatus.AVAILABLE,
        ))
        photos_repo.save(Photo(None, listing.listing_id, f"/static/demo/{photo}.jpg"))

