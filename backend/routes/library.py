"""A customer's digital library: the PDFs they have bought, and downloading them."""
from .. import ebooks
from ..router import ApiError, FileResponse, route


@route("GET", "/api/library", auth="user")
def my_library(req):
    rows = req.conn.execute(
        """
        SELECT oi.*, o.created_at AS bought_at
        FROM order_items oi JOIN orders o ON o.id = oi.order_id
        WHERE o.user_id = ? AND oi.format = 'pdf' AND o.status != 'cancelled'
        ORDER BY o.id DESC, oi.id
        """,
        (req.user["id"],),
    ).fetchall()
    books, seen = [], set()
    for r in rows:
        key = r["book_id"] or f"item-{r['id']}"
        if key in seen:  # bought twice: keep the most recent purchase
            continue
        seen.add(key)
        books.append({
            "itemId": r["id"],
            "bookId": r["book_id"],
            "orderId": r["order_id"],
            "title": r["title"],
            "authors": r["authors"],
            "edition": r["edition"],
            "subject": r["subject"],
            "cover": r["cover"],
            "boughtAt": r["bought_at"],
        })
    return {"books": books}


@route("GET", "/api/library/<id>/download", auth="user")
def download(req, id):
    item = req.conn.execute(
        """
        SELECT oi.*, o.user_id, o.status, o.id AS order_id
        FROM order_items oi JOIN orders o ON o.id = oi.order_id
        WHERE oi.id = ? AND oi.format = 'pdf'
        """,
        (id,),
    ).fetchone()
    # 404 rather than 403 for other people's items, so ids can't be probed.
    if item is None or item["user_id"] != req.user["id"]:
        raise ApiError(404, "Download not found.")
    if item["status"] == "cancelled":
        raise ApiError(403, "This order was cancelled, so the PDF is no longer available.")

    book = req.conn.execute("SELECT description FROM books WHERE id = ?", (item["book_id"],)).fetchone()
    data = ebooks.pdf_for_download(item, req.user, item["order_id"], book["description"] if book else "")
    filename = f"{item['slug'] or 'book'}.pdf"
    return FileResponse(data, filename, "application/pdf")
