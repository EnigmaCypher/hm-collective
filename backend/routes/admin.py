"""Admin dashboard: stats, catalogue management and order fulfilment."""
from .. import config, ebooks, validation
from ..router import ApiError, route
from ..seed_data import slugify
from .books import book_out
from .orders import load_order, order_out


@route("GET", "/api/admin/stats", auth="admin")
def stats(req):
    c = req.conn
    one = lambda sql: c.execute(sql).fetchone()[0]  # noqa: E731
    return {
        "revenueCents": one("SELECT COALESCE(SUM(total_cents), 0) FROM orders WHERE status != 'cancelled'"),
        "orders": one("SELECT COUNT(*) FROM orders"),
        "pendingOrders": one("SELECT COUNT(*) FROM orders WHERE status IN ('pending', 'processing')"),
        "customers": one("SELECT COUNT(*) FROM users WHERE is_admin = 0"),
        "books": one("SELECT COUNT(*) FROM books"),
        "lowStock": one("SELECT COUNT(*) FROM books WHERE stock <= 5"),
        "pdfSales": one(
            "SELECT COUNT(*) FROM order_items oi JOIN orders o ON o.id = oi.order_id "
            "WHERE oi.format = 'pdf' AND o.status != 'cancelled'"
        ),
        "subscribers": one("SELECT COUNT(*) FROM subscribers"),
    }


# ---------- Books ----------

@route("GET", "/api/admin/books", auth="admin")
def admin_books(req):
    rows = req.conn.execute("SELECT * FROM books ORDER BY id DESC").fetchall()
    books = []
    for r in rows:
        b = book_out(r)
        b["pdfFile"] = ebooks.licensed_file(r["slug"]) is not None
        books.append(b)
    return {
        "books": books,
        "subjects": list(config.SUBJECTS),
        "levels": list(config.LEVELS),
        "programs": [{"key": k, "name": v} for k, v in config.PROGRAMS.items()],
    }


def _book_fields(body: dict) -> dict:
    cover = validation.text(body, "cover", "Cover image", required=False, max_len=500)
    if cover and not cover.startswith(("/", "https://", "http://")):
        raise ApiError(400, "Cover image must be a path starting with / or a full http(s) URL.")
    year = validation.integer(body, "year", "Year", required=False, minimum=1450, maximum=2100)
    pdf = validation.integer(body, "pdfCents", "PDF price", required=False, minimum=0, maximum=10_000_000)
    programs = body.get("programs") or []
    if not isinstance(programs, list) or any(p not in config.PROGRAMS for p in programs):
        raise ApiError(400, "Unknown degree programme.")
    level = validation.text(body, "level", "Level", required=False, max_len=40)
    return {
        "title": validation.text(body, "title", "Title", max_len=200),
        "subtitle": validation.text(body, "subtitle", "Subtitle", required=False, max_len=200),
        "authors": validation.text(body, "authors", "Authors", max_len=300),
        "edition": validation.text(body, "edition", "Edition", required=False, max_len=60),
        "publisher": validation.text(body, "publisher", "Publisher", required=False, max_len=120),
        "year": year,
        "subject": validation.text(body, "subject", "Subject", max_len=40),
        "topic": validation.text(body, "topic", "Topic", required=False, max_len=60),
        "level": level,
        "programs": ",".join(p for p in config.PROGRAMS if p in programs),
        "description": validation.text(body, "description", "Description", required=False, max_len=3000),
        "print_cents": validation.integer(body, "printCents", "Print price", minimum=0, maximum=10_000_000),
        "pdf_cents": pdf,
        "stock": validation.integer(body, "stock", "Stock", minimum=0, maximum=100_000),
        "cover": cover,
        "featured": 1 if body.get("featured") else 0,
    }


def _unique_slug(conn, fields: dict) -> str:
    surname = fields["authors"].split(",")[0].strip().split(" ")[-1]
    base = slugify(f"{fields['title']} {surname}") or "book"
    slug, n = base, 2
    while conn.execute("SELECT 1 FROM books WHERE slug = ?", (slug,)).fetchone():
        slug, n = f"{base[:76]}-{n}", n + 1
    return slug


COLUMNS = ("title", "subtitle", "authors", "edition", "publisher", "year", "subject", "topic", "level",
           "programs", "description", "print_cents", "pdf_cents", "stock", "cover", "featured")


@route("POST", "/api/admin/books", auth="admin")
def create_book(req):
    f = _book_fields(req.body)
    f["slug"] = _unique_slug(req.conn, f)
    cols = ("slug",) + COLUMNS
    cur = req.conn.execute(
        f"INSERT INTO books ({', '.join(cols)}) VALUES ({', '.join(':' + c for c in cols)})", f
    )
    row = req.conn.execute("SELECT * FROM books WHERE id = ?", (cur.lastrowid,)).fetchone()
    return 201, {"book": book_out(row)}


@route("PUT", "/api/admin/books/<id>", auth="admin")
def update_book(req, id):
    # The slug never changes, so the PDF file name and past downloads keep working.
    f = _book_fields(req.body)
    cur = req.conn.execute(
        f"UPDATE books SET {', '.join(f'{c} = :{c}' for c in COLUMNS)} WHERE id = :id", {**f, "id": id}
    )
    if cur.rowcount == 0:
        raise ApiError(404, "Book not found.")
    row = req.conn.execute("SELECT * FROM books WHERE id = ?", (id,)).fetchone()
    return {"book": book_out(row)}


@route("DELETE", "/api/admin/books/<id>", auth="admin")
def delete_book(req, id):
    # Past orders keep their own copy of the title and price, and bought PDFs stay downloadable.
    cur = req.conn.execute("DELETE FROM books WHERE id = ?", (id,))
    if cur.rowcount == 0:
        raise ApiError(404, "Book not found.")
    return {"ok": True}


# ---------- Orders ----------

@route("GET", "/api/admin/orders", auth="admin")
def all_orders(req):
    rows = req.conn.execute(
        """
        SELECT o.*, u.name AS customer_name, u.email AS customer_email,
               (SELECT SUM(quantity) FROM order_items WHERE order_id = o.id) AS item_count
        FROM orders o JOIN users u ON u.id = o.user_id
        ORDER BY o.id DESC
        """
    ).fetchall()
    orders = []
    for r in rows:
        o = order_out(r)
        o["customer"] = {"name": r["customer_name"], "email": r["customer_email"]}
        orders.append(o)
    return {"orders": orders, "statuses": list(config.ORDER_STATUSES)}


@route("PATCH", "/api/admin/orders/<id>", auth="admin")
def update_order_status(req, id):
    status = validation.text(req.body, "status", "Status", max_len=20).lower()
    if status not in config.ORDER_STATUSES:
        raise ApiError(400, "Unknown order status.")
    row, items = load_order(req.conn, id)
    if row is None:
        raise ApiError(404, "Order not found.")

    # Cancelling returns print copies to stock (and removes PDF access);
    # re-opening a cancelled order takes the copies again.
    print_items = [i for i in items if i["format"] == "print" and i["book_id"] is not None]
    if status == "cancelled" and row["status"] != "cancelled":
        for i in print_items:
            req.conn.execute("UPDATE books SET stock = stock + ? WHERE id = ?", (i["quantity"], i["book_id"]))
    elif row["status"] == "cancelled" and status != "cancelled":
        for i in print_items:
            cur = req.conn.execute(
                "UPDATE books SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (i["quantity"], i["book_id"], i["quantity"]),
            )
            if cur.rowcount != 1:
                raise ApiError(409, f"Not enough print stock of {i['title']} to re-open this order.")

    req.conn.execute("UPDATE orders SET status = ? WHERE id = ?", (status, id))
    row, items = load_order(req.conn, id)
    return {"order": order_out(row, items)}
