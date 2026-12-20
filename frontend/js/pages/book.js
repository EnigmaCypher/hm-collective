import { api, session } from '../api.js';
import { cart, MAX_QTY } from '../cart.js';
import {
  initLayout, icons, esc, money, param, bookCard, coverHTML, emptyState, addToCart, defaultFormat,
  PROGRAMS, STORE_NAME,
} from '../ui.js';

initLayout();

const view = document.getElementById('book-view');
const id = Number(param('id'));
const PROGRAM_NAME = Object.fromEntries(PROGRAMS.map((p) => [p.key, p.name]));
const subjectUrl = (s) => `/shop.html?subject=${encodeURIComponent(s)}`;

function printNote(stock) {
  if (stock <= 0) return '<span class="note out">Out of stock</span>';
  if (stock <= 5) return `<span class="note low">Only ${stock} left</span>`;
  return '<span class="note ok">In stock, ships in 1–2 days</span>';
}

function formatOption(fmt, b, checked) {
  const isPdf = fmt === 'pdf';
  const available = isPdf ? b.hasPdf : b.stock > 0;
  const price = isPdf ? b.pdfCents : b.printCents;
  return `
    <label class="format-option">
      <input type="radio" name="format" value="${fmt}" ${checked ? 'checked' : ''} ${available ? '' : 'disabled'}>
      <span class="box">
        <span class="head">${isPdf ? icons.file : icons.book}${isPdf ? 'PDF edition' : 'Print copy'}</span>
        <span class="amount">${available || !isPdf ? money(price) : '—'}</span>
        ${isPdf
          ? `<span class="note ${b.hasPdf ? '' : 'out'}">${b.hasPdf ? 'Instant download' : 'Not available as a PDF'}</span>`
          : printNote(b.stock)}
      </span>
    </label>`;
}

function render(b) {
  document.title = `${b.title} — ${STORE_NAME}`;
  document.getElementById('crumbs').innerHTML = `
    <a href="/">Home</a><span class="sep">/</span>
    <a href="${subjectUrl(b.subject)}">${esc(b.subject)}</a><span class="sep">/</span>
    <span>${esc(b.title)}</span>`;

  const format = defaultFormat(b);
  const publine = [b.edition, [b.publisher, b.year].filter(Boolean).join(', ')].filter(Boolean).join(' · ');
  const degreeTags = b.programs
    .map((key) => `<a class="tag degree" href="/shop.html?program=${key}">${icons.cap}${esc(PROGRAM_NAME[key] || key)}</a>`)
    .join('');

  view.innerHTML = `
    <div class="book-detail">
      <div class="detail-media">${coverHTML(b)}</div>
      <div class="detail-info">
        <a class="eyebrow" href="${subjectUrl(b.subject)}">${esc(b.subject)}${b.topic ? ` · ${esc(b.topic)}` : ''}</a>
        <h1>${esc(b.title)}</h1>
        ${b.subtitle ? `<p class="subtitle">${esc(b.subtitle)}</p>` : ''}
        <p class="byline">by <strong>${esc(b.authors)}</strong></p>
        ${publine ? `<p class="publine">${esc(publine)}</p>` : ''}
        <div class="tag-row">
          ${b.level ? `<span class="tag">${esc(b.level)}</span>` : ''}
          ${degreeTags}
        </div>

        <div class="formats" role="radiogroup" aria-label="Format">
          ${formatOption('print', b, format === 'print')}
          ${formatOption('pdf', b, format === 'pdf')}
        </div>
        <div id="owned-slot"></div>

        <div class="buy-row">
          <div class="qty" id="qty-group" role="group" aria-label="Quantity">
            <button type="button" data-step="-1" aria-label="Decrease quantity">${icons.minus}</button>
            <input type="number" id="qty" value="1" min="1" aria-label="Quantity">
            <button type="button" data-step="1" aria-label="Increase quantity">${icons.plus}</button>
          </div>
          <button class="btn btn-primary btn-lg" type="button" id="add-btn" ${format ? '' : 'disabled'}>
            ${format ? `${icons.bag} Add to cart` : 'Sold out'}
          </button>
          <button class="btn btn-secondary btn-lg" type="button" id="buy-btn" ${format ? '' : 'disabled'}>Buy now</button>
        </div>

        <ul class="detail-perks" id="perks"></ul>
      </div>
    </div>

    <div class="detail-section">
      <h2>About this book</h2>
      <p class="desc">${esc(b.description)}</p>
    </div>

    <div class="detail-section">
      <h2>Details</h2>
      <dl class="spec">
        <dt>Authors</dt><dd>${esc(b.authors)}</dd>
        ${b.edition ? `<dt>Edition</dt><dd>${esc(b.edition)}</dd>` : ''}
        ${b.publisher ? `<dt>Publisher</dt><dd>${esc(b.publisher)}</dd>` : ''}
        ${b.year ? `<dt>Published</dt><dd>${esc(b.year)}</dd>` : ''}
        <dt>Subject</dt><dd><a href="${subjectUrl(b.subject)}">${esc(b.subject)}</a>${b.topic ? ` · ${esc(b.topic)}` : ''}</dd>
        ${b.level ? `<dt>Level</dt><dd>${esc(b.level)}</dd>` : ''}
        <dt>Formats</dt><dd>Print${b.hasPdf ? ' · PDF' : ''}</dd>
        ${b.programs.length ? `<dt>Recommended for</dt><dd>${b.programs.map((k) => esc(PROGRAM_NAME[k] || k)).join(', ')}</dd>` : ''}
      </dl>
    </div>`;

  if (!format) return;

  const qtyGroup = document.getElementById('qty-group');
  const qtyInput = document.getElementById('qty');
  const minus = view.querySelector('[data-step="-1"]');
  const plus = view.querySelector('[data-step="1"]');
  const perks = document.getElementById('perks');
  const selected = () => view.querySelector('input[name="format"]:checked')?.value;

  const maxQty = Math.max(1, Math.min(MAX_QTY, b.stock));
  const setQty = (n) => {
    const value = Math.max(1, Math.min(maxQty, Number.isFinite(n) ? Math.floor(n) : 1));
    qtyInput.value = value;
    minus.disabled = value <= 1;
    plus.disabled = value >= maxQty;
  };

  const onFormat = () => {
    const fmt = selected();
    // A PDF is a personal licence: one per customer, so no quantity picker.
    qtyGroup.hidden = fmt !== 'print';
    setQty(1);
    perks.innerHTML = fmt === 'pdf'
      ? `<li>${icons.download}<span><strong>Download straight away</strong> from your library after paying</span></li>
         <li>${icons.file}<span><strong>DRM-free PDF</strong>, licensed to you and stamped with your name</span></li>
         <li>${icons.shield}<span><strong>Re-download any time</strong> from any device you sign in on</span></li>`
      : `<li>${icons.truck}<span><strong>Free shipping</strong> on print orders over PKR 2,000</span></li>
         <li>${icons.returns}<span><strong>30-day returns</strong> on print copies in their original condition</span></li>
         <li>${icons.box}<span><strong>Carefully packed</strong> so corners arrive sharp</span></li>`;
  };
  onFormat();

  view.querySelectorAll('input[name="format"]').forEach((r) => r.addEventListener('change', onFormat));
  view.querySelectorAll('[data-step]').forEach((btn) =>
    btn.addEventListener('click', () => setQty(Number(qtyInput.value) + Number(btn.dataset.step))));
  qtyInput.addEventListener('change', () => setQty(Number(qtyInput.value)));

  const quantity = () => (selected() === 'pdf' ? 1 : Number(qtyInput.value));

  document.getElementById('add-btn').addEventListener('click', () => {
    addToCart(b, selected(), quantity());
  });

  document.getElementById('buy-btn').addEventListener('click', () => {
    const fmt = selected();
    // If this edition is already in the cart, go straight to checkout without adding more.
    if (cart.quantityOf(b.id, fmt) === 0 && !addToCart(b, fmt, quantity())) return;
    location.href = '/checkout.html';
  });
}

/** If the signed-in reader already owns the PDF, offer the download instead of a second purchase. */
async function showOwnership(b) {
  if (!b.hasPdf || !session.user) return;
  try {
    const { books } = await api('/library');
    const owned = books.find((x) => x.bookId === b.id);
    if (!owned) return;
    document.getElementById('owned-slot').innerHTML = `
      <div class="owned-note">
        <span><strong>You own the PDF edition.</strong> It’s in your library.</span>
        <button class="btn btn-primary btn-sm" type="button" data-download="${owned.itemId}">${icons.download} Download PDF</button>
      </div>`;
    const pdf = view.querySelector('input[name="format"][value="pdf"]');
    if (pdf) {
      pdf.disabled = true;
      pdf.closest('.format-option').querySelector('.note').textContent = 'Already in your library';
      if (pdf.checked) {
        const print = view.querySelector('input[name="format"][value="print"]');
        if (print && !print.disabled) {
          print.checked = true;
          print.dispatchEvent(new Event('change'));
        } else {
          view.querySelectorAll('#add-btn, #buy-btn').forEach((btn) => { btn.disabled = true; });
        }
      }
    }
  } catch { /* not signed in any more, or offline: just skip the note */ }
}

async function load() {
  if (!Number.isInteger(id) || id < 1) return notFound();
  try {
    const { book, related } = await api(`/books/${id}`);
    render(book);
    showOwnership(book);
    if (related.length) {
      document.getElementById('related-subject').textContent = book.subject;
      const link = document.getElementById('related-link');
      link.href = subjectUrl(book.subject);
      link.innerHTML = `See all ${icons.arrow}`;
      document.getElementById('related-grid').innerHTML = related.map(bookCard).join('');
      document.getElementById('related-section').hidden = false;
    }
  } catch (err) {
    if (err.status === 404) notFound();
    else view.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load this book', text: err.message });
  }
}

function notFound() {
  document.title = `Book not found — ${STORE_NAME}`;
  view.innerHTML = emptyState({
    icon: icons.book,
    title: 'Book not found',
    text: 'This book may have been removed, or the link is incorrect.',
    action: '<a class="btn btn-primary" href="/shop.html">Browse all books</a>',
  });
}

load();
