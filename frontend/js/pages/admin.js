import { api } from '../api.js';
import {
  initLayout, requireUser, icons, esc, money, formatDate, statusBadge, emptyState,
  setLoading, showFormError, toast, coverHTML, shortAuthors,
} from '../ui.js';

initLayout();

const root = document.getElementById('admin-root');
const state = {
  books: [], subjects: [], levels: [], programs: [], orders: [], statuses: [], editing: null,
};

/* ---------- Stats ---------- */
async function loadStats() {
  const s = await api('/admin/stats');
  const cards = [
    { icon: icons.dollar, label: 'Revenue', value: money(s.revenueCents), sub: 'Excludes cancelled orders' },
    { icon: icons.box, label: 'Orders', value: s.orders, sub: `${s.pendingOrders} print orders to fulfil` },
    { icon: icons.book, label: 'Books', value: s.books, sub: `${s.lowStock} low on print stock (≤ 5)` },
    { icon: icons.download, label: 'PDF sales', value: s.pdfSales, sub: `${s.customers} customers · ${s.subscribers} subscribers` },
  ];
  document.getElementById('stats').innerHTML = cards
    .map((c) => `
      <div class="stat">
        <div class="k">${c.icon}${c.label}</div>
        <div class="v">${esc(c.value)}</div>
        <div class="s">${esc(c.sub)}</div>
      </div>`)
    .join('');
}

/* ---------- Books ---------- */
const bookRows = document.getElementById('book-rows');
const bookSearch = document.getElementById('book-search');
const subjectFilter = document.getElementById('book-subject');

function stockBadge(stock) {
  if (stock <= 0) return '<span class="badge badge-danger">Out of stock</span>';
  if (stock <= 5) return `<span class="badge badge-warning">${stock} left</span>`;
  return `<span>${stock}</span>`;
}

function pdfCell(b) {
  if (!b.hasPdf) return '<span class="muted">—</span>';
  const file = b.pdfFile
    ? '<span class="badge badge-success">File added</span>'
    : '<span class="badge badge-neutral" title="No licensed file yet: buyers get a sample PDF">Sample</span>';
  return `${money(b.pdfCents)}<br>${file}`;
}

function renderBooks() {
  const term = bookSearch.value.trim().toLowerCase();
  const subject = subjectFilter.value;
  const rows = state.books.filter((b) =>
    (!subject || b.subject === subject)
    && (!term || [b.title, b.authors, b.topic, b.publisher].some((v) => (v || '').toLowerCase().includes(term))));

  bookRows.innerHTML = rows.length
    ? rows.map((b) => `
        <tr data-id="${b.id}">
          <td><div class="prod">
            <div class="thumb">${coverHTML(b)}</div>
            <div><strong><a href="/book.html?id=${b.id}">${esc(b.title)}</a></strong><small>${esc(shortAuthors(b.authors))}${b.edition ? ` · ${esc(b.edition)}` : ''} · #${b.id}</small></div>
          </div></td>
          <td>${esc(b.subject)}${b.topic ? `<br><small class="muted">${esc(b.topic)}</small>` : ''}</td>
          <td class="num">${money(b.printCents)}</td>
          <td class="num">${pdfCell(b)}</td>
          <td class="num">${stockBadge(b.stock)}</td>
          <td>${b.featured ? '<span class="badge badge-info">Featured</span>' : '<span class="muted">—</span>'}</td>
          <td><div class="actions">
            <button class="btn btn-secondary btn-sm" type="button" data-edit>${icons.edit} Edit</button>
            <button class="btn btn-danger btn-sm" type="button" data-delete aria-label="Delete ${esc(b.title)}">${icons.trash}</button>
          </div></td>
        </tr>`).join('')
    : `<tr><td colspan="7">${emptyState({ icon: icons.book, title: term || subject ? 'No matching books' : 'No books yet' })}</td></tr>`;
}

function fillFormOptions() {
  const subjects = [...new Set([...state.subjects, ...state.books.map((b) => b.subject)])];
  const topics = [...new Set(state.books.map((b) => b.topic).filter(Boolean))].sort();
  document.getElementById('subject-options').innerHTML = subjects.map((s) => `<option value="${esc(s)}">`).join('');
  document.getElementById('topic-options').innerHTML = topics.map((t) => `<option value="${esc(t)}">`).join('');
  const current = subjectFilter.value;
  subjectFilter.innerHTML = `<option value="">All subjects</option>${subjects.map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join('')}`;
  subjectFilter.value = subjects.includes(current) ? current : '';
  document.getElementById('b-level').innerHTML = `<option value="">—</option>${state.levels.map((l) => `<option value="${esc(l)}">${esc(l)}</option>`).join('')}`;
  document.getElementById('b-programs').innerHTML = state.programs
    .map((p) => `<label class="checkbox"><input type="checkbox" name="programs" value="${esc(p.key)}"> ${esc(p.name)}</label>`)
    .join('');
}

async function loadBooks() {
  const data = await api('/admin/books');
  Object.assign(state, { books: data.books, subjects: data.subjects, levels: data.levels, programs: data.programs });
  fillFormOptions();
  renderBooks();
}

bookSearch.addEventListener('input', renderBooks);
subjectFilter.addEventListener('change', renderBooks);

bookRows.addEventListener('click', async (e) => {
  const row = e.target.closest('tr[data-id]');
  if (!row) return;
  const book = state.books.find((b) => b.id === Number(row.dataset.id));
  if (e.target.closest('[data-edit]')) openBookModal(book);
  if (e.target.closest('[data-delete]')) {
    if (!confirm(`Delete "${book.title}"? This cannot be undone. Past orders keep their copy, and bought PDFs stay downloadable.`)) return;
    try {
      await api(`/admin/books/${book.id}`, { method: 'DELETE' });
      toast(`${book.title} deleted.`, { type: 'success' });
      await Promise.all([loadBooks(), loadStats()]);
    } catch (err) {
      toast(err.message, { type: 'error' });
    }
  }
});

/* ---------- Book modal ---------- */
const modal = document.getElementById('book-modal');
const form = document.getElementById('book-form');
const formError = document.getElementById('book-error');
const fileNote = document.getElementById('b-file-note');
const field = (name) => form.elements.namedItem(name);
const dollars = (cents) => (cents === null || cents === undefined ? '' : (cents / 100).toFixed(2));

function openBookModal(book = null) {
  state.editing = book;
  form.reset();
  showFormError(formError, '');
  document.getElementById('book-modal-title').textContent = book ? 'Edit book' : 'Add book';
  if (book) {
    for (const name of ['title', 'subtitle', 'authors', 'edition', 'publisher', 'subject', 'topic', 'level', 'cover', 'description']) {
      field(name).value = book[name] ?? '';
    }
    field('year').value = book.year ?? '';
    field('print').value = dollars(book.printCents);
    field('pdf').value = book.hasPdf ? dollars(book.pdfCents) : '';
    field('stock').value = book.stock;
    field('featured').checked = book.featured;
    form.querySelectorAll('input[name="programs"]').forEach((c) => { c.checked = book.programs.includes(c.value); });
    fileNote.innerHTML = book.pdfFile
      ? `PDF file: <code>ebooks/${esc(book.slug)}.pdf</code> — added. Buyers download this file.`
      : `PDF file: <code>ebooks/${esc(book.slug)}.pdf</code> — not added yet, so buyers get a sample PDF. Save the licensed file under this name to deliver the real edition.`;
    fileNote.hidden = false;
  } else {
    field('stock').value = 20;
    fileNote.hidden = true;
  }
  modal.classList.add('open');
  modal.setAttribute('aria-hidden', 'false');
  setTimeout(() => field('title').focus(), 50);
}

function closeBookModal() {
  modal.classList.remove('open');
  modal.setAttribute('aria-hidden', 'true');
  state.editing = null;
}

modal.addEventListener('click', (e) => {
  if (e.target === modal || e.target.closest('[data-close]')) closeBookModal();
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape' && modal.classList.contains('open')) closeBookModal();
});

const toCents = (value) => (value === '' ? null : Math.round(Number(value) * 100));

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  const value = (name) => field(name).value.trim();
  const print = toCents(value('print'));
  const pdf = toCents(value('pdf'));
  const stock = value('stock') === '' ? null : Number(value('stock'));
  const year = value('year') === '' ? null : Number(value('year'));

  let problem = '';
  if (!value('title')) problem = 'Please enter a title.';
  else if (!value('authors')) problem = 'Please enter at least one author.';
  else if (!value('subject')) problem = 'Please choose a subject.';
  else if (print === null || !Number.isFinite(print) || print < 0) problem = 'Please enter a valid print price.';
  else if (pdf !== null && (!Number.isFinite(pdf) || pdf < 0)) problem = 'Please enter a valid PDF price, or leave it blank.';
  else if (stock === null || !Number.isInteger(stock) || stock < 0) problem = 'Stock must be a whole number of 0 or more.';
  else if (year !== null && (!Number.isInteger(year) || year < 1450 || year > 2100)) problem = 'Please enter a valid year.';
  showFormError(formError, problem);
  if (problem) return;

  const body = {
    title: value('title'),
    subtitle: value('subtitle'),
    authors: value('authors'),
    edition: value('edition'),
    publisher: value('publisher'),
    year,
    subject: value('subject'),
    topic: value('topic'),
    level: value('level'),
    programs: [...form.querySelectorAll('input[name="programs"]:checked')].map((c) => c.value),
    description: value('description'),
    printCents: print,
    pdfCents: pdf,
    stock,
    cover: value('cover'),
    featured: field('featured').checked,
  };

  const button = document.getElementById('book-save');
  setLoading(button, true);
  try {
    const editing = state.editing;
    if (editing) await api(`/admin/books/${editing.id}`, { method: 'PUT', body });
    else await api('/admin/books', { method: 'POST', body });
    toast(editing ? 'Book updated.' : 'Book added.', { type: 'success' });
    closeBookModal();
    await Promise.all([loadBooks(), loadStats()]);
  } catch (err) {
    showFormError(formError, err.message);
  } finally {
    setLoading(button, false);
  }
});

/* ---------- Orders ---------- */
const orderRows = document.getElementById('order-rows');
const orderFilter = document.getElementById('order-filter');
const kind = (o) => (o.hasPrint && o.hasDigital ? 'Print + PDF' : o.hasDigital ? 'PDF' : 'Print');

function renderOrders() {
  const filter = orderFilter.value;
  const rows = state.orders.filter((o) => !filter || o.status === filter);
  document.getElementById('order-count').textContent = `${rows.length} order${rows.length === 1 ? '' : 's'}`;

  orderRows.innerHTML = rows.length
    ? rows.map((o) => `
        <tr data-id="${o.id}">
          <td><a href="/order.html?id=${o.id}"><strong>#${o.id}</strong></a></td>
          <td><strong>${esc(o.customer.name)}</strong><br><small class="muted">${esc(o.customer.email)}</small></td>
          <td>${formatDate(o.createdAt)}</td>
          <td>${kind(o)}</td>
          <td class="num">${o.itemCount}</td>
          <td class="num"><strong>${money(o.totalCents)}</strong></td>
          <td>
            <label class="sr-only" for="status-${o.id}">Status for order ${o.id}</label>
            <select class="select" id="status-${o.id}" data-status>
              ${state.statuses.map((s) => `<option value="${s}" ${s === o.status ? 'selected' : ''}>${s[0].toUpperCase() + s.slice(1)}</option>`).join('')}
            </select>
          </td>
        </tr>`).join('')
    : `<tr><td colspan="7">${emptyState({ icon: icons.box, title: filter ? `No ${filter} orders` : 'No orders yet', text: 'Orders placed by customers will appear here.' })}</td></tr>`;
}

async function loadOrders() {
  const { orders, statuses } = await api('/admin/orders');
  state.orders = orders;
  if (!state.statuses.length) {
    state.statuses = statuses;
    orderFilter.innerHTML += statuses.map((s) => `<option value="${s}">${s[0].toUpperCase() + s.slice(1)}</option>`).join('');
  }
  renderOrders();
}

orderFilter.addEventListener('change', renderOrders);

orderRows.addEventListener('change', async (e) => {
  if (!e.target.matches('[data-status]')) return;
  const row = e.target.closest('tr');
  const id = Number(row.dataset.id);
  const select = e.target;
  const order = state.orders.find((o) => o.id === id);
  if (select.value === 'cancelled' && order?.hasDigital
    && !confirm(`Cancel order #${id}? The customer will no longer be able to download its PDFs.`)) {
    renderOrders();
    return;
  }
  select.disabled = true;
  try {
    const { order: updated } = await api(`/admin/orders/${id}`, { method: 'PATCH', body: { status: select.value } });
    toast(`Order #${id} marked as ${updated.status}.`, { type: 'success' });
    await Promise.all([loadOrders(), loadStats(), loadBooks()]);
  } catch (err) {
    toast(err.message, { type: 'error' });
    renderOrders(); // reset the dropdown
  }
});

/* ---------- Tabs ---------- */
document.querySelector('.tabs').addEventListener('click', (e) => {
  const tab = e.target.closest('[data-tab]');
  if (!tab) return;
  document.querySelectorAll('.tabs [data-tab]').forEach((b) => {
    const active = b === tab;
    b.classList.toggle('active', active);
    b.setAttribute('aria-selected', String(active));
  });
  document.getElementById('tab-books').hidden = tab.dataset.tab !== 'books';
  document.getElementById('tab-orders').hidden = tab.dataset.tab !== 'orders';
});

/* ---------- Start ---------- */
async function init() {
  const user = await requireUser({ admin: true });
  if (!user) return;
  if (user.forbidden) {
    root.innerHTML = emptyState({
      icon: icons.lock,
      title: 'Admins only',
      text: 'Your account does not have access to the admin dashboard.',
      action: '<a class="btn btn-primary" href="/">Back to the store</a>',
    });
    return;
  }

  document.getElementById('new-book').innerHTML = `${icons.plus} Add book`;
  document.getElementById('new-book').addEventListener('click', () => openBookModal());
  document.querySelector('#book-modal [data-close].icon-btn').innerHTML = icons.close;

  try {
    await Promise.all([loadStats(), loadBooks(), loadOrders()]);
  } catch (err) {
    root.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load the dashboard', text: err.message });
  }
}

init();
