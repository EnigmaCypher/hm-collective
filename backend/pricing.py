"""Cart pricing. Prices always come from the database, never from the browser."""
from . import config
from .router import ApiError

MAX_LINES = 50
MAX_QUANTITY = 99


def parse_items(raw) -> dict:
    """Turn [{"bookId": 1, "format": "print", "quantity": 2}, ...] into {(book_id, format): quantity}.

    A PDF is a personal licence, so its quantity is always 1.
    """
    if not isinstance(raw, list) or not raw:
        raise ApiError(400, "Your cart is empty.")
    if len(raw) > MAX_LINES:
        raise ApiError(400, f"A cart can hold at most {MAX_LINES} different items.")
    items: dict[tuple[int, str], int] = {}
    for entry in raw:
        if not isinstance(entry, dict):
            raise ApiError(400, "Invalid cart item.")
        book_id = entry.get("bookId")
        fmt = entry.get("format", "print")
        qty = entry.get("quantity", 1)
        if not isinstance(book_id, int) or isinstance(book_id, bool) or book_id < 1:
            raise ApiError(400, "Invalid book in cart.")
        if fmt not in config.FORMATS:
            raise ApiError(400, "Format must be print or pdf.")
        if not isinstance(qty, int) or isinstance(qty, bool) or not 1 <= qty <= MAX_QUANTITY:
            raise ApiError(400, f"Quantity must be between 1 and {MAX_QUANTITY}.")
        key = (book_id, fmt)
        items[key] = 1 if fmt == "pdf" else min(items.get(key, 0) + qty, MAX_QUANTITY)
    return items


def coupon_discount(code: str, subtotal_cents: int):
    """Return (discount_cents, error_message). Empty code gives (0, None)."""
    if not code:
        return 0, None
    coupon = config.COUPONS.get(code.upper())
    if not coupon:
        return 0, "That coupon code isn't valid."
    percent, minimum = coupon
    if subtotal_cents < minimum:
        return 0, f"{code.upper()} needs a subtotal of at least PKR {minimum / 100:,.0f}."
    return round(subtotal_cents * percent / 100), None


def shipping_for(print_subtotal: int) -> int:
    """Shipping applies to print books only, and is free once they reach the threshold."""
    if print_subtotal <= 0 or print_subtotal >= config.FREE_SHIPPING_THRESHOLD_CENTS:
        return 0
    return config.FLAT_SHIPPING_CENTS


def price_cart(conn, items: dict, coupon: str = "") -> dict:
    """Price a cart. Returns lines, totals and any problems (missing books, stock, no PDF edition)."""
    ids = sorted({book_id for book_id, _ in items})
    rows = []
    if ids:
        placeholders = ",".join("?" * len(ids))
        rows = conn.execute(f"SELECT * FROM books WHERE id IN ({placeholders})", ids).fetchall()
    by_id = {row["id"]: row for row in rows}

    lines, problems = [], []
    subtotal = print_subtotal = 0
    for (book_id, fmt), qty in items.items():
        key = f"{book_id}:{fmt}"
        book = by_id.get(book_id)
        if book is None:
            problems.append({"key": key, "bookId": book_id, "format": fmt, "removable": True,
                             "message": "This book is no longer available."})
            continue
        if fmt == "pdf":
            if book["pdf_cents"] is None:
                problems.append({"key": key, "bookId": book_id, "format": fmt, "removable": True,
                                 "message": "A PDF edition of this book is no longer offered."})
                continue
            unit, stock = book["pdf_cents"], None
        else:
            unit, stock = book["print_cents"], book["stock"]
            if stock < qty:
                problems.append({
                    "key": key, "bookId": book_id, "format": fmt, "removable": False,
                    "message": "Print copy out of stock." if stock == 0 else f"Only {stock} print copies left.",
                })
        line_total = unit * qty
        subtotal += line_total
        if fmt == "print":
            print_subtotal += line_total
        lines.append({
            "key": key,
            "bookId": book_id,
            "format": fmt,
            "slug": book["slug"],
            "title": book["title"],
            "authors": book["authors"],
            "edition": book["edition"],
            "subject": book["subject"],
            "cover": book["cover"],
            "priceCents": unit,
            "quantity": qty,
            "stock": stock,
            "hasPdf": book["pdf_cents"] is not None,
            "lineTotalCents": line_total,
        })

    coupon = (coupon or "").strip().upper()
    discount, coupon_error = coupon_discount(coupon, subtotal)
    has_print = any(l["format"] == "print" for l in lines)
    shipping = shipping_for(print_subtotal) if has_print else 0
    return {
        "lines": lines,
        "problems": problems,
        "coupon": coupon if coupon and not coupon_error else None,
        "couponError": coupon_error,
        "subtotalCents": subtotal,
        "printSubtotalCents": print_subtotal,
        "discountCents": discount,
        "shippingCents": shipping,
        "totalCents": subtotal - discount + shipping,
        "hasPrint": has_print,
        "hasDigital": any(l["format"] == "pdf" for l in lines),
        "freeShippingThresholdCents": config.FREE_SHIPPING_THRESHOLD_CENTS,
    }
