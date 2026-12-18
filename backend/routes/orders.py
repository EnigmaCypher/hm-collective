"""Cart quotes, checkout and a customer's order history."""
from .. import config, validation
from ..pricing import parse_items, price_cart
from ..router import ApiError, route


def item_out(i, order_status: str) -> dict:
    return {
        "itemId": i["id"],
        "bookId": i["book_id"],
        "format": i["format"],
        "title": i["title"],
        "authors": i["authors"],
        "edition": i["edition"],
        "subject": i["subject"],
        "cover": i["cover"],
        "priceCents": i["price_cents"],
        "quantity": i["quantity"],
        "downloadable": i["format"] == "pdf" and order_status != "cancelled",
    }


def order_out(row, items=None) -> dict:
    out = {
        "id": row["id"],
        "status": row["status"],
        "subtotalCents": row["subtotal_cents"],
        "discountCents": row["discount_cents"],
        "shippingCents": row["shipping_cents"],
        "totalCents": row["total_cents"],
        "coupon": row["coupon"],
        "paymentMethod": config.PAYMENT_METHODS.get(row["payment_method"], row["payment_method"]),
        "hasPrint": bool(row["has_print"]),
        "hasDigital": bool(row["has_digital"]),
        "shipping": {
            "fullName": row["ship_name"],
            "phone": row["ship_phone"],
            "address": row["ship_address"],
            "city": row["ship_city"],
            "postalCode": row["ship_postal"],
            "country": row["ship_country"],
        } if row["has_print"] else None,
        "createdAt": row["created_at"],
    }
    if "item_count" in row.keys():
        out["itemCount"] = row["item_count"]
    if items is not None:
        out["items"] = [item_out(i, row["status"]) for i in items]
    return out


def load_order(conn, order_id: int):
    row = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if row is None:
        return None, None
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ? ORDER BY id", (order_id,)).fetchall()
    return row, items


@route("POST", "/api/cart/quote")
def quote(req):
    raw = req.body.get("items")
    items = parse_items(raw) if raw else {}
    return price_cart(req.conn, items, str(req.body.get("coupon") or ""))


@route("POST", "/api/orders", auth="user")
def create_order(req):
    items = parse_items(req.body.get("items"))
    quote = price_cart(req.conn, items, str(req.body.get("coupon") or ""))
    if quote["problems"]:
        raise ApiError(409, "Some items in your cart changed. Please review your cart and try again.")
    if quote["couponError"]:
        raise ApiError(400, quote["couponError"])
    has_print, has_digital = quote["hasPrint"], quote["hasDigital"]

    payment = str(req.body.get("paymentMethod") or ("online" if has_digital else "cod"))
    if payment not in config.PAYMENT_METHODS:
        raise ApiError(400, "Please choose a payment method.")
    if payment == "cod" and has_digital:
        raise ApiError(400, "Cash on delivery is only for print-only orders. Choose online payment to buy PDF editions.")

    ship = dict.fromkeys(("name", "phone", "address", "city", "postal", "country"), "")
    if has_print:
        shipping = req.body.get("shipping") or {}
        if not isinstance(shipping, dict):
            raise ApiError(400, "Shipping details are required for print books.")
        ship = {
            "name": validation.text(shipping, "fullName", "Full name", max_len=100),
            "phone": validation.text(shipping, "phone", "Phone", min_len=6, max_len=30),
            "address": validation.text(shipping, "address", "Address", min_len=5, max_len=200),
            "city": validation.text(shipping, "city", "City", max_len=80),
            "postal": validation.text(shipping, "postalCode", "Postal code", min_len=3, max_len=20),
            "country": validation.text(shipping, "country", "Country", max_len=60),
        }

    # Reserve print stock atomically: the WHERE clause stops two buyers taking the last copy.
    for line in quote["lines"]:
        if line["format"] != "print":
            continue
        cur = req.conn.execute(
            "UPDATE books SET stock = stock - ? WHERE id = ? AND stock >= ?",
            (line["quantity"], line["bookId"], line["quantity"]),
        )
        if cur.rowcount != 1:
            raise ApiError(409, f"Sorry, the last print copies of {line['title']} just sold.")

    # A PDF-only order is complete as soon as it is paid: the files are ready in the library.
    status = "pending" if has_print else "delivered"
    cur = req.conn.execute(
        """
        INSERT INTO orders (user_id, status, subtotal_cents, discount_cents, shipping_cents, total_cents,
                            coupon, payment_method, has_print, has_digital, ship_name, ship_phone,
                            ship_address, ship_city, ship_postal, ship_country)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            req.user["id"], status, quote["subtotalCents"], quote["discountCents"], quote["shippingCents"],
            quote["totalCents"], quote["coupon"], payment, int(has_print), int(has_digital),
            ship["name"], ship["phone"], ship["address"], ship["city"], ship["postal"], ship["country"],
        ),
    )
    order_id = cur.lastrowid
    req.conn.executemany(
        """
        INSERT INTO order_items (order_id, book_id, format, slug, title, authors, edition, subject, cover,
                                 price_cents, quantity)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        [
            (order_id, l["bookId"], l["format"], l["slug"], l["title"], l["authors"], l["edition"],
             l["subject"], l["cover"], l["priceCents"], l["quantity"])
            for l in quote["lines"]
        ],
    )
    row, order_items = load_order(req.conn, order_id)
    return 201, {"order": order_out(row, order_items)}


@route("GET", "/api/orders", auth="user")
def my_orders(req):
    rows = req.conn.execute(
        """
        SELECT o.*, (SELECT SUM(quantity) FROM order_items WHERE order_id = o.id) AS item_count
        FROM orders o WHERE o.user_id = ? ORDER BY o.id DESC
        """,
        (req.user["id"],),
    ).fetchall()
    # One query for every item of these orders, grouped in Python (avoids one query per order).
    items_by_order: dict[int, list] = {}
    if rows:
        ids = [r["id"] for r in rows]
        for i in req.conn.execute(
            f"SELECT * FROM order_items WHERE order_id IN ({','.join('?' * len(ids))}) ORDER BY id", ids
        ):
            items_by_order.setdefault(i["order_id"], []).append(i)
    return {"orders": [order_out(r, items_by_order.get(r["id"], [])) for r in rows]}


@route("GET", "/api/orders/<id>", auth="user")
def get_order(req, id):
    row, items = load_order(req.conn, id)
    # Customers only see their own orders; admins can see any.
    if row is None or (row["user_id"] != req.user["id"] and not req.user["is_admin"]):
        raise ApiError(404, "Order not found.")
    return {"order": order_out(row, items)}
