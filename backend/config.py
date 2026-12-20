"""Central configuration for the H&M Collective bookstore backend."""
import os
from pathlib import Path

STORE_NAME = "H&M Collective"

BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "collective.db"

# Licensed PDF files live here, named <book-slug>.pdf. They are never served as
# static files: customers download them through /api/library/... after buying.
EBOOKS_DIR = BASE_DIR / "ebooks"

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8000"))

# Sessions
SESSION_COOKIE = "hmc_session"
SESSION_DAYS = 7

# Requests
MAX_BODY_BYTES = 1_000_000  # 1 MB

# Pricing. Currency is Pakistani rupees (PKR). All money is stored in 1/100 of a rupee
# (400 PKR = 40000) so there are no floating-point errors.
FREE_SHIPPING_THRESHOLD_CENTS = 200_000  # free shipping when print books total 2,000 PKR or more
FLAT_SHIPPING_CENTS = 15_000             # otherwise 150 PKR (PDF-only orders never pay shipping)
COUPONS = {
    # code: (percent off, minimum subtotal in cents)
    "WELCOME10": (10, 0),
    "SEMESTER20": (20, 300_000),
}

# Catalogue
SUBJECTS = (
    "Computer Science",
    "Mathematics",
    "Physics",
    "Engineering",
    "Chemistry & Biology",
    "Non-fiction",
    "Fiction",
)
# Degree programmes a book can be recommended for.
PROGRAMS = {
    "cs": "BS Computer Science",
    "math": "BS Mathematics",
    "physics": "BS Physics",
    "eng": "BS Engineering",
}
# The subject whose books come first when browsing a programme's recommendations.
PROGRAM_SUBJECT = {
    "cs": "Computer Science",
    "math": "Mathematics",
    "physics": "Physics",
    "eng": "Engineering",
}
FORMATS = {"print": "Print", "pdf": "PDF"}
LEVELS = ("Introductory", "Intermediate", "Advanced", "General readers")

PAYMENT_METHODS = {
    "cod": "Cash on delivery",
    "online": "Online payment (demo)",
}
ORDER_STATUSES = ("pending", "processing", "shipped", "delivered", "cancelled")

# Default admin account, created on first run if no admin exists.
ADMIN_NAME = "Store Admin"
ADMIN_EMAIL = os.environ.get("ADMIN_EMAIL", "admin@hmcollective.test")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "admin12345")
