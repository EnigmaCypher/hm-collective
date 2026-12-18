"""Small endpoints: newsletter sign-up and store settings for the frontend."""
from .. import config, validation
from ..router import route


@route("POST", "/api/newsletter")
def subscribe(req):
    email = validation.email(req.body)
    req.conn.execute("INSERT OR IGNORE INTO subscribers (email) VALUES (?)", (email,))
    return {"message": "Thanks! You're on the list."}


@route("GET", "/api/store")
def store_settings(req):
    return {
        "name": config.STORE_NAME,
        "freeShippingThresholdCents": config.FREE_SHIPPING_THRESHOLD_CENTS,
        "flatShippingCents": config.FLAT_SHIPPING_CENTS,
    }
