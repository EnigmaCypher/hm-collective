"""PDF editions.

When a customer downloads a PDF they bought, the store sends ebooks/<slug>.pdf if the
shop owner has added that file (it must be a copy you are licensed to sell). Until then
it builds a short sample PDF on the fly, stamped with the buyer's name and order number,
so the whole purchase-and-download flow can be tested end to end.

The sample is written with the standard library only: a PDF is plain text objects plus
a table of byte offsets, which is all this module produces.
"""
import re
import textwrap
import unicodedata
from datetime import datetime, timezone

from . import config

SLUG_RE = re.compile(r"^[a-z0-9-]{1,80}$")
PAGE_W, PAGE_H = 595, 842  # A4 in points


def licensed_file(slug: str):
    """Path of the shop owner's real PDF for this book, or None if there isn't one."""
    if not SLUG_RE.match(slug or ""):
        return None
    path = (config.EBOOKS_DIR / f"{slug}.pdf").resolve()
    if path.parent != config.EBOOKS_DIR.resolve() or not path.is_file():
        return None
    return path


def pdf_for_download(item, buyer, order_id: int, description: str = "") -> bytes:
    path = licensed_file(item["slug"])
    if path is not None:
        return path.read_bytes()
    return sample_pdf(
        title=item["title"],
        authors=item["authors"],
        edition=item["edition"],
        slug=item["slug"],
        description=description,
        buyer_name=buyer["name"],
        buyer_email=buyer["email"],
        order_id=order_id,
    )


# ---------- Sample PDF ----------

def _text(value: str) -> str:
    """Encode text for a PDF string in WinAnsi, escaping the characters PDF reserves."""
    out = []
    for ch in value:
        try:
            ch.encode("cp1252")
        except UnicodeEncodeError:
            ch = unicodedata.normalize("NFKD", ch).encode("ascii", "ignore").decode() or "?"
        out.append(ch)
    s = "".join(out)
    return s.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _wrap(value: str, size: float, width: float) -> list[str]:
    # Helvetica averages roughly half an em per character.
    return textwrap.wrap(value, max(10, int(width / (size * 0.5)))) or [""]


class _Page:
    def __init__(self):
        self.ops: list[str] = []

    def rect(self, x, y, w, h, rgb):
        self.ops.append(f"{rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} rg {x} {y} {w} {h} re f")

    def text(self, x, y, value, size=11, bold=False, rgb=(0.1, 0.12, 0.16)):
        font = "F2" if bold else "F1"
        self.ops.append(
            f"BT /{font} {size} Tf {rgb[0]:.3f} {rgb[1]:.3f} {rgb[2]:.3f} rg {x} {y} Td ({_text(value)}) Tj ET"
        )

    def paragraph(self, x, y, value, size=11, width=480, leading=1.45, **kw) -> float:
        for line in _wrap(value, size, width):
            self.text(x, y, line, size, **kw)
            y -= size * leading
        return y

    def stream(self) -> bytes:
        return "\n".join(self.ops).encode("cp1252")


def _build(pages: list[_Page], title: str) -> bytes:
    n = len(pages)
    page_ids = [5 + 2 * i for i in range(n)]
    info_id = 5 + 2 * n
    objects: dict[int, bytes] = {
        1: b"<< /Type /Catalog /Pages 2 0 R >>",
        2: f"<< /Type /Pages /Kids [{' '.join(f'{p} 0 R' for p in page_ids)}] /Count {n} >>".encode(),
        3: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        4: b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        info_id: f"<< /Title ({_text(title)}) /Producer ({_text(config.STORE_NAME)}) >>".encode("cp1252"),
    }
    for page_id, page in zip(page_ids, pages):
        content = page.stream()
        objects[page_id] = (
            f"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {PAGE_W} {PAGE_H}] "
            f"/Resources << /Font << /F1 3 0 R /F2 4 0 R >> >> /Contents {page_id + 1} 0 R >>"
        ).encode()
        objects[page_id + 1] = b"<< /Length %d >>\nstream\n" % len(content) + content + b"\nendstream"

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets = {}
    for obj_id in sorted(objects):
        offsets[obj_id] = len(out)
        out += b"%d 0 obj\n" % obj_id + objects[obj_id] + b"\nendobj\n"
    xref = len(out)
    size = max(objects) + 1
    out += b"xref\n0 %d\n0000000000 65535 f \n" % size
    for obj_id in range(1, size):
        out += b"%010d 00000 n \n" % offsets[obj_id]
    out += b"trailer\n<< /Size %d /Root 1 0 R /Info %d 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (size, info_id, xref)
    return bytes(out)


def sample_pdf(*, title, authors, edition, slug, description, buyer_name, buyer_email, order_id) -> bytes:
    navy, cream, gold = (0.12, 0.18, 0.30), (0.96, 0.93, 0.86), (0.85, 0.66, 0.29)
    licence = f"Licensed to {buyer_name} ({buyer_email}) - Order #{order_id}"

    cover = _Page()
    cover.rect(0, 0, PAGE_W, PAGE_H, navy)
    cover.rect(56, 640, 90, 5, gold)
    cover.text(56, 680, config.STORE_NAME.upper() + "  -  DIGITAL EDITION", 10, bold=True, rgb=gold)
    y = cover.paragraph(56, 590, title, size=30, width=470, leading=1.2, bold=True, rgb=cream)
    y = cover.paragraph(56, y - 18, authors, size=14, width=470, rgb=cream)
    if edition:
        cover.text(56, y - 8, edition, 11, rgb=(0.75, 0.78, 0.85))
    cover.text(56, 80, "SAMPLE FILE", 10, bold=True, rgb=gold)
    cover.paragraph(56, 62, licence, size=9, width=480, rgb=(0.75, 0.78, 0.85))

    about = _Page()
    about.rect(56, 760, 60, 4, gold)
    about.text(56, 730, "About this file", 22, bold=True)
    y = 696
    paragraphs = [
        f"This is a sample PDF produced by the {config.STORE_NAME} store. It stands in for the licensed "
        f"digital edition of “{title}”.",
        "To sell the real edition, obtain the right to distribute it from the publisher, then save the PDF "
        f"as ebooks/{slug}.pdf in the store folder. Customers who buy the PDF will then download that "
        "file instead of this one.",
    ]
    for para in paragraphs:
        y = about.paragraph(56, y, para, size=12) - 10
    if description:
        about.text(56, y - 10, "About the book", 14, bold=True)
        y = about.paragraph(56, y - 34, description, size=12) - 10
    about.rect(56, y - 70, 483, 64, (0.95, 0.94, 0.91))
    about.text(72, y - 30, licence, 10, bold=True)
    downloaded = datetime.now(timezone.utc).strftime("%d %B %Y, %H:%M UTC")
    about.text(72, y - 50, f"Downloaded {downloaded}", 10)
    about.text(56, 50, f"{config.STORE_NAME}  -  {title}", 8, rgb=(0.5, 0.52, 0.56))

    return _build([cover, about], title)
