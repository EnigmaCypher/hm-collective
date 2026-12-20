# H&M Collective — Online Bookstore

An online bookshop for students and curious readers. It stocks the most recommended course books for
**BS Computer Science, Mathematics, Physics and Engineering**, plus popular science, non-fiction and a
small fiction shelf. Every book can be bought as a **print copy** (shipped) and most also as a
**PDF edition** (downloaded straight away from the customer's library).

The frontend is **HTML + CSS + JavaScript** and the backend is **Python** (REST API + SQLite database).
Nothing to install beyond Python 3.9+.

## Run it

**Option 1:** double-click `start.bat`. It starts the server and opens your browser.

**Option 2:** in a terminal inside this folder:

```powershell
python server.py
```

Then open **http://localhost:8000**. Press `Ctrl+C` to stop.

On first run the database (`data/collective.db`) is created and filled with **123 books**.

### Admin login

| Email                     | Password     |
|---------------------------|--------------|
| `admin@hmcollective.test` | `admin12345` |

After signing in, open **Admin dashboard** from the account menu (or go to `/admin.html`).
Change the password before putting this anywhere public: set the `ADMIN_EMAIL` /
`ADMIN_PASSWORD` environment variables before the first run (or delete `data/collective.db` to recreate it).

### Coupon codes

| Code         | Discount | Minimum subtotal |
|--------------|----------|------------------|
| `WELCOME10`  | 10% off  | none             |
| `SEMESTER20` | 20% off  | PKR 3,000        |

Shipping only applies to print books: free when the print books total PKR 2,000 or more, otherwise PKR 150.
PDF-only orders never pay shipping. Change these in `backend/config.py`.

## The catalogue

| Subject             | Books | Examples |
|---------------------|------:|----------|
| Computer Science    | 31 | Introduction to Algorithms, SICP, Computer Systems: A Programmer's Perspective, Operating System Concepts |
| Mathematics         | 22 | Stewart's Calculus, Linear Algebra Done Right, Rudin, Spivak, Dummit & Foote |
| Physics             | 18 | Halliday & Resnick, Griffiths, Taylor, The Feynman Lectures, Kittel |
| Engineering         | 19 | Hibbeler, Sedra & Smith, Oppenheim & Willsky, Çengel & Boles, Callister |
| Chemistry & Biology | 6  | Atkins' Physical Chemistry, Clayden, Campbell Biology |
| Non-fiction         | 19 | A Brief History of Time, Gödel, Escher, Bach, The Code Book |
| Fiction             | 8  | Foundation, Dune, Frankenstein, Flatland |

Each book carries real bibliographic details (authors, edition, publisher, year), a subject, topic and
level, and the degree programmes it's recommended for. Course books are tagged with every programme
that uses them, so Stewart's Calculus shows up for all four degrees and Discrete Mathematics for CS and
Maths. The data lives in `backend/seed_data.py`; the descriptions there were written for this store.

**About the data:** prices and stock are made up for the demo. ISBNs and page counts are left out
rather than guessed. There are no star ratings or reviews, because there are no real customer reviews
yet. Covers are drawn in CSS from each book's title, authors and subject; to use real cover images, put
them in `frontend/images/` and set the book's *Cover image* in the admin dashboard.

## Print and PDF

- **Print copy:** has a stock count; the quantity can be changed; ships to an address.
- **PDF edition:** one licence per customer (quantity is always 1). After paying, it appears in
  **My library** and on the order page with a **Download** button. Downloads are only available to the
  signed-in buyer, and stop working if the order is cancelled.

**PDF files.** The store looks for the licensed file at `ebooks/<book-slug>.pdf` (the admin dashboard
shows each book's exact file name). Until you add one, buyers receive a short *sample* PDF, generated on
the fly and stamped with their name and order number, that says the real file hasn't been added yet.
Only add PDFs you have the right to distribute (from the publisher or author, or openly licensed books);
selling copies of commercial textbooks without a licence is copyright infringement. See `ebooks/README.txt`.

**Payment.** Checkout offers *cash on delivery* (print-only orders) and *Online payment (demo)*, which
asks for no card details and charges nothing. Before taking real money, connect a payment provider:
add a method to `PAYMENT_METHODS` in `backend/config.py` and confirm payment in `create_order`
(`backend/routes/orders.py`) before the order is saved.

## Features

**Customers**
- Home page with reading lists per degree, popular science and fiction rows, and newsletter sign-up
- Subject bar on every page, and a shop page with live search (title, author, publisher, topic),
  degree / subject / format / price filters and sorting; filters live in the URL so links can be shared
- Book pages with a print/PDF format picker, stock status, details table and related books;
  shows *"You own the PDF edition"* with a download button when you've already bought it
- Cart with format badges, quantity controls, coupons, a free-shipping bar for print, and a one-click
  *Get the PDF instead* when a print copy sells out
- Checkout that only asks for an address when there are print books
- Order history, order pages with a delivery timeline for print, and **My library** for PDFs
- Sign up / sign in (passwords are hashed; sessions use HttpOnly cookies)

**Admins**
- Dashboard with revenue, orders, books, low stock and PDF sales
- Add, edit and delete books: details, print and PDF prices, stock, degree programmes, cover, featured
- See which PDFs have a real file and which still give buyers the sample
- Update order status (cancelling returns print copies to stock and turns off PDF downloads)

**Backend**
- Prices and totals are always calculated on the server from the database, never trusted from the browser
- Print stock is reserved atomically, so two customers can't buy the last copy
- Input validation, parameterised SQL, path-traversal protection, security headers
- Downloads are checked against the signed-in buyer on every request; the `ebooks/` folder is never served directly

## Project structure

```
ecommerce-website/
├── server.py              ← start here: python server.py
├── start.bat              ← double-click to run on Windows
├── backend/               ← Python backend (standard library only)
│   ├── server.py          ← HTTP server: static files, JSON API, file downloads
│   ├── router.py          ← tiny URL router (@route decorator) + FileResponse
│   ├── db.py              ← SQLite schema + first-run seeding
│   ├── auth.py            ← password hashing + sessions
│   ├── pricing.py         ← cart totals, coupons, shipping
│   ├── ebooks.py          ← finds licensed PDFs, or builds the sample PDF
│   ├── validation.py      ← request field validation
│   ├── config.py          ← store name, subjects, degrees, coupons, shipping, admin account
│   ├── seed_data.py       ← the 123-book catalogue
│   └── routes/            ← API endpoints
│       ├── books.py       ← catalogue, search, subjects, degree programmes
│       ├── account.py     ← register / login / logout / me
│       ├── orders.py      ← cart quote, checkout, order history
│       ├── library.py     ← my PDFs + downloads
│       ├── admin.py       ← stats, book CRUD, order status
│       └── misc.py        ← newsletter, store settings
├── frontend/              ← HTML, CSS, JavaScript
│   ├── index.html  shop.html  book.html  cart.html  checkout.html  library.html
│   ├── login.html  register.html  orders.html  order.html  admin.html  404.html
│   ├── css/style.css      ← theme, CSS book covers, layout
│   ├── js/
│   │   ├── api.js         ← fetch wrapper + session
│   │   ├── cart.js        ← cart stored in localStorage ({bookId, format, quantity})
│   │   ├── ui.js          ← header, footer, covers, book cards, downloads, toasts, icons
│   │   ├── summary.js     ← order totals markup
│   │   └── pages/         ← one script per page
│   └── images/            ← favicon + placeholder
├── ebooks/                ← licensed PDF files go here (see README.txt)
└── data/collective.db     ← SQLite database (created on first run)
```

## API reference

| Method | Endpoint                        | Who      | Purpose |
|--------|---------------------------------|----------|---------|
| GET    | `/api/books`                    | anyone   | List books. Query: `q, subject, program (cs, math, physics, eng), format (pdf, print), min, max, sort (recommended, newest, title, price-asc, price-desc), featured, ids, limit` |
| GET    | `/api/books/:id`                | anyone   | One book + related books |
| GET    | `/api/subjects`                 | anyone   | Subjects with book counts |
| GET    | `/api/programs`                 | anyone   | Degree programmes with book counts |
| POST   | `/api/cart/quote`               | anyone   | Price a cart: `{items:[{bookId, format, quantity}], coupon}` |
| POST   | `/api/auth/register`            | anyone   | `{name, email, password}` |
| POST   | `/api/auth/login`               | anyone   | `{email, password}` |
| POST   | `/api/auth/logout`              | anyone   | End the session |
| GET    | `/api/auth/me`                  | anyone   | The signed-in user, or `null` |
| POST   | `/api/orders`                   | customer | Place an order: `{items, coupon, paymentMethod, shipping}` (shipping only for print) |
| GET    | `/api/orders`                   | customer | My orders, with their items |
| GET    | `/api/orders/:id`               | customer | One of my orders |
| GET    | `/api/library`                  | customer | PDFs I've bought |
| GET    | `/api/library/:itemId/download` | customer | Download a PDF I've bought |
| POST   | `/api/newsletter`               | anyone   | `{email}` |
| GET    | `/api/admin/stats`              | admin    | Dashboard numbers |
| GET    | `/api/admin/books`              | admin    | All books + subjects, levels, programmes |
| POST   | `/api/admin/books`              | admin    | Create a book |
| PUT    | `/api/admin/books/:id`          | admin    | Update a book (its slug, and so its PDF file name, never changes) |
| DELETE | `/api/admin/books/:id`          | admin    | Delete a book (past orders and bought PDFs are kept) |
| GET    | `/api/admin/orders`             | admin    | All orders |
| PATCH  | `/api/admin/orders/:id`         | admin    | `{status}`: pending, processing, shipped, delivered, cancelled |

Money is always sent as whole hundredths of a rupee (e.g. `40000` = PKR 400). `pdfCents: null` means no PDF edition.

## Common tasks

- **Reset the store:** stop the server, delete `data/collective.db`, start it again.
- **Use another port:** `$env:PORT=8001; python server.py`
- **Add a book:** Admin dashboard → *Add book*, or add a row to the right subject list in `backend/seed_data.py`
  and reset the store.
- **Sell the real PDF of a book:** save the licensed file as `ebooks/<slug>.pdf`; no restart needed.
- **Add a subject or degree programme:** edit `SUBJECTS`, `PROGRAMS` and `PROGRAM_SUBJECT` in
  `backend/config.py`, and `SUBJECTS` / `PROGRAMS` at the top of `frontend/js/ui.js`.
