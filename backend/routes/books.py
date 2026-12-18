"""Public catalogue endpoints: books, subjects and degree programmes."""
from .. import config
from ..router import ApiError, route

SORTS = {
    "recommended": "featured DESC, id ASC",
    "newest": "year DESC, id ASC",
    "title": "title COLLATE NOCASE ASC",
    "price-asc": "print_cents ASC, id ASC",
    "price-desc": "print_cents DESC, id ASC",
}


def program_list(value: str) -> list[str]:
    return [p for p in (value or "").split(",") if p in config.PROGRAMS]


def book_out(row) -> dict:
    programs = program_list(row["programs"])
    return {
        "id": row["id"],
        "slug": row["slug"],
        "title": row["title"],
        "subtitle": row["subtitle"],
        "authors": row["authors"],
        "edition": row["edition"],
        "publisher": row["publisher"],
        "year": row["year"],
        "subject": row["subject"],
        "topic": row["topic"],
        "level": row["level"],
        "programs": programs,
        "programNames": [config.PROGRAMS[p] for p in programs],
        "description": row["description"],
        "printCents": row["print_cents"],
        "pdfCents": row["pdf_cents"],
        "hasPdf": row["pdf_cents"] is not None,
        "stock": row["stock"],
        "cover": row["cover"],
        "featured": bool(row["featured"]),
    }


def _like(term: str) -> str:
    escaped = term.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
    return f"%{escaped}%"


def _cents(value: str):
    try:
        return round(float(value) * 100)
    except ValueError:
        return None


SEARCH_COLUMNS = ("title", "subtitle", "authors", "publisher", "topic", "subject", "description")


@route("GET", "/api/books")
def list_books(req):
    sql = ["SELECT * FROM books WHERE 1 = 1"]
    args: list = []

    q = req.arg("q")
    if q:
        # Every word must match somewhere, so "griffiths quantum" finds the right book.
        for word in q.split()[:8]:
            sql.append("AND (" + " OR ".join(f"{c} LIKE ? ESCAPE '\\'" for c in SEARCH_COLUMNS) + ")")
            args += [_like(word)] * len(SEARCH_COLUMNS)

    subject = req.arg("subject")
    if subject:
        sql.append("AND subject = ? COLLATE NOCASE")
        args.append(subject)

    program = req.arg("program")
    if program in config.PROGRAMS:
        sql.append("AND (',' || programs || ',') LIKE ?")
        args.append(f"%,{program},%")

    fmt = req.arg("format")
    if fmt == "pdf":
        sql.append("AND pdf_cents IS NOT NULL")
    elif fmt == "print":
        sql.append("AND stock > 0")

    if req.arg("featured") in ("1", "true"):
        sql.append("AND featured = 1")

    ids = [int(x) for x in req.arg("ids").split(",") if x.strip().isdigit()][:100]
    if ids:
        sql.append(f"AND id IN ({','.join('?' * len(ids))})")
        args += ids

    min_price, max_price = _cents(req.arg("min")), _cents(req.arg("max"))
    if req.arg("min") and min_price is not None:
        sql.append("AND print_cents >= ?")
        args.append(min_price)
    if req.arg("max") and max_price is not None:
        sql.append("AND print_cents <= ?")
        args.append(max_price)

    sort = req.arg("sort")
    order = SORTS.get(sort, SORTS["recommended"])
    if program in config.PROGRAMS and sort in ("", "recommended"):
        # Within a degree, show that degree's own subject first, then supporting books.
        order = "(subject = ?) DESC, " + order
        args.append(config.PROGRAM_SUBJECT[program])
    sql.append("ORDER BY " + order)

    limit = req.arg("limit")
    if limit.isdigit():
        sql.append("LIMIT ?")
        args.append(min(int(limit), 200))

    rows = req.conn.execute(" ".join(sql), args).fetchall()
    return {"books": [book_out(r) for r in rows]}


@route("GET", "/api/books/<id>")
def get_book(req, id):
    row = req.conn.execute("SELECT * FROM books WHERE id = ?", (id,)).fetchone()
    if not row:
        raise ApiError(404, "Book not found.")
    related = req.conn.execute(
        """
        SELECT * FROM books WHERE id != ? AND subject = ?
        ORDER BY (topic = ?) DESC, featured DESC, id ASC LIMIT 6
        """,
        (id, row["subject"], row["topic"]),
    ).fetchall()
    return {"book": book_out(row), "related": [book_out(r) for r in related]}


@route("GET", "/api/subjects")
def list_subjects(req):
    counts = dict(req.conn.execute("SELECT subject, COUNT(*) FROM books GROUP BY subject").fetchall())
    # Known subjects first, in a sensible order, then anything an admin has added.
    names = [s for s in config.SUBJECTS if s in counts] + sorted(s for s in counts if s not in config.SUBJECTS)
    return {"subjects": [{"name": s, "count": counts[s]} for s in names]}


@route("GET", "/api/programs")
def list_programs(req):
    out = []
    for key, name in config.PROGRAMS.items():
        count = req.conn.execute(
            "SELECT COUNT(*) FROM books WHERE (',' || programs || ',') LIKE ?", (f"%,{key},%",)
        ).fetchone()[0]
        out.append({"key": key, "name": name, "count": count})
    return {"programs": out}
