// Shared UI: icons, formatting, book covers and cards, header/footer, toasts and downloads.
import { session } from './api.js';
import { cart } from './cart.js';

export const STORE_NAME = 'H&M Collective';

/* ---------- Icons ---------- */
const svg = (body, extra = '') =>
  `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" ${extra}>${body}</svg>`;

export const icons = {
  logo: svg('<path d="M12 6.5C10.2 5 7.6 4.5 4 4.7v13.6c3.6-.2 6.2.3 8 1.8 1.8-1.5 4.4-2 8-1.8V4.7c-3.6-.2-6.2.3-8 1.8Z"/><path d="M12 6.5v13.6"/>', 'stroke-width="2"'),
  book: svg('<path d="M12 6.5C10.2 5 7.6 4.5 4 4.7v13.6c3.6-.2 6.2.3 8 1.8 1.8-1.5 4.4-2 8-1.8V4.7c-3.6-.2-6.2.3-8 1.8Z"/><path d="M12 6.5v13.6"/>'),
  library: svg('<path d="M4 4h3.5v16H4zM9.5 4H13v16H9.5z"/><path d="m15 5.2 3.3-.9 3.2 15-3.3.9z"/>'),
  search: svg('<circle cx="11" cy="11" r="7"/><path d="m20 20-3.5-3.5"/>'),
  bag: svg('<path d="M5.5 7.5h13l1 12.5h-15l1-12.5Z"/><path d="M9 7.5a3 3 0 0 1 6 0"/>'),
  user: svg('<circle cx="12" cy="8" r="4"/><path d="M4 21a8 8 0 0 1 16 0"/>'),
  menu: svg('<path d="M4 7h16M4 12h16M4 17h16"/>'),
  close: svg('<path d="M6 6l12 12M18 6 6 18"/>'),
  plus: svg('<path d="M12 5v14M5 12h14"/>'),
  minus: svg('<path d="M5 12h14"/>'),
  arrow: svg('<path d="M5 12h14M13 6l6 6-6 6"/>'),
  truck: svg('<path d="M2.5 6.5h11v9.5h-11z"/><path d="M13.5 10h4l3 3.2V16h-7"/><circle cx="6.5" cy="17.5" r="1.8"/><circle cx="17" cy="17.5" r="1.8"/>'),
  download: svg('<path d="M12 4v11M7 10l5 5 5-5"/><path d="M5 20h14"/>'),
  file: svg('<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8l-5-5Z"/><path d="M14 3v5h5"/><path d="M9 13h6M9 17h4"/>'),
  returns: svg('<path d="M3 12a9 9 0 0 1 15.5-6.3L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-15.5 6.3L3 16"/><path d="M3 21v-5h5"/>'),
  shield: svg('<path d="M12 3 5 6v6c0 4.5 3 7.5 7 9 4-1.5 7-4.5 7-9V6l-7-3Z"/><path d="m9 12 2 2 4-4"/>'),
  check: svg('<path d="m5 12 5 5L20 7"/>', 'stroke-width="2.4"'),
  trash: svg('<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>'),
  box: svg('<path d="m12 3 8 4.5v9L12 21l-8-4.5v-9L12 3Z"/><path d="m4 7.5 8 4.5 8-4.5M12 12v9"/>'),
  logout: svg('<path d="M15 4h3a2 2 0 0 1 2 2v12a2 2 0 0 1-2 2h-3"/><path d="M10 17l-5-5 5-5M5 12h11"/>'),
  dashboard: svg('<rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/>'),
  edit: svg('<path d="M4 20h4L19 9l-4-4L4 16v4Z"/><path d="m14 6 4 4"/>'),
  filter: svg('<path d="M4 6h16M7 12h10M10 18h4"/>'),
  lock: svg('<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>'),
  dollar: svg('<path d="M12 3v18M16.5 7.5C16 6 14.3 5 12 5c-2.8 0-4.5 1.4-4.5 3.3 0 4.4 9 2.5 9 7 0 2-1.9 3.5-4.5 3.5-2.4 0-4.2-1-4.8-2.8"/>'),
  users: svg('<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20a6.5 6.5 0 0 1 13 0"/><path d="M16 4.5a3.5 3.5 0 0 1 0 7M18 14.5a6.5 6.5 0 0 1 3.5 5.5"/>'),
  alert: svg('<path d="M12 3 2 20h20L12 3Z"/><path d="M12 10v4M12 17h.01"/>'),
  info: svg('<circle cx="12" cy="12" r="9"/><path d="M12 11v5M12 8h.01"/>'),
  code: svg('<path d="m8 7-5 5 5 5M16 7l5 5-5 5M14 4l-4 16"/>'),
  sigma: svg('<path d="M18 6V4H6l6 8-6 8h12v-2"/>'),
  atom: svg('<circle cx="12" cy="12" r="1.6"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(60 12 12)"/><ellipse cx="12" cy="12" rx="9.5" ry="3.8" transform="rotate(120 12 12)"/>'),
  gear: svg('<circle cx="12" cy="12" r="3"/><path d="M12 2.8v2.4M12 18.8v2.4M4.2 7.5l2.1 1.2M17.7 15.3l2.1 1.2M4.2 16.5l2.1-1.2M17.7 8.7l2.1-1.2"/><circle cx="12" cy="12" r="6.5"/>'),
  cap: svg('<path d="m2 9 10-5 10 5-10 5L2 9Z"/><path d="M6 11v5c3 2.5 9 2.5 12 0v-5M22 9v6"/>'),
};

/* ---------- Formatting ---------- */
const currency = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD' });
export const money = (cents) => currency.format((cents || 0) / 100);

export function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (c) => (
    { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]
  ));
}
export const esc = escapeHtml;

export function formatDate(value) {
  // The server stores UTC times as "YYYY-MM-DD HH:MM:SS".
  const d = new Date(String(value).replace(' ', 'T') + 'Z');
  return Number.isNaN(d.getTime())
    ? value
    : d.toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
}

export const param = (name) => new URLSearchParams(location.search).get(name);
export const PLACEHOLDER_IMG = '/images/placeholder.svg';
export const FORMAT_LABEL = { print: 'Print', pdf: 'PDF' };

export const SUBJECTS = [
  'Computer Science', 'Mathematics', 'Physics', 'Engineering', 'Chemistry & Biology', 'Non-fiction', 'Fiction',
];
export const PROGRAMS = [
  { key: 'cs', name: 'BS Computer Science', short: 'Computer Science', icon: icons.code },
  { key: 'math', name: 'BS Mathematics', short: 'Mathematics', icon: icons.sigma },
  { key: 'physics', name: 'BS Physics', short: 'Physics', icon: icons.atom },
  { key: 'eng', name: 'BS Engineering', short: 'Engineering', icon: icons.gear },
];

/** "Thomas H. Cormen, Charles E. Leiserson, ..." -> "Cormen, Leiserson, Rivest & Stein". */
export function shortAuthors(authors, max = 3) {
  const names = String(authors || '').split(',').map((n) => n.trim()).filter(Boolean);
  if (names.length === 1) return names[0];
  const surname = (n) => {
    const parts = n.split(' ').filter((p) => !/^(Jr\.?|Sr\.?|II|III)$/.test(p));
    return parts[parts.length - 1] || n;
  };
  const list = names.map(surname);
  if (list.length > max) return `${list[0]} et al.`;
  return list.length === 2 ? list.join(' & ') : `${list.slice(0, -1).join(', ')} & ${list[list.length - 1]}`;
}

/* ---------- Book covers ----------
   Covers are drawn with CSS from the book's own details, so every title (including ones an
   admin adds later) gets a consistent cover without image files. Colours follow the subject. */
const PALETTES = {
  'Computer Science': [['#1d2b4f', '#f3ead8', '#e0a84a'], ['#24395f', '#eef1f7', '#7fc1c9'], ['#13203d', '#eaf0f8', '#e86f4f']],
  Mathematics: [['#6e1f2b', '#f6eadb', '#e6b85c'], ['#4f1a26', '#f3e6d6', '#d88a6a'], ['#8a2f35', '#fbefe1', '#f2c46d']],
  Physics: [['#0f4a52', '#e9f3ef', '#f0b65a'], ['#163a44', '#e9f3ef', '#8fd3c7'], ['#1c5560', '#f4efe2', '#f28b5b']],
  Engineering: [['#8c4517', '#fbefe0', '#f3cf7a'], ['#6e3a12', '#f6ead8', '#f0c065'], ['#3b3f46', '#f1ece2', '#f08a3c']],
  'Chemistry & Biology': [['#2e5a35', '#eef5e6', '#e7c35f'], ['#24493a', '#eaf3ec', '#f08a5d']],
  'Non-fiction': [['#efe6d2', '#1d1d1f', '#b5542c'], ['#2b2b2e', '#f2ead8', '#d9a441'], ['#e4dccb', '#22304f', '#7a2a33']],
  Fiction: [['#3d2350', '#f2e8f5', '#e8b04b'], ['#1b2440', '#e6ecf7', '#e36f5a'], ['#5a2340', '#fbe9ef', '#f1c35b']],
};
const ALL_PALETTES = Object.values(PALETTES).flat();

function hash(text) {
  let h = 0;
  for (const ch of String(text)) h = (h * 31 + ch.charCodeAt(0)) >>> 0;
  return h;
}

export function coverHTML(book) {
  if (book.cover) {
    return `<div class="cover has-img"><img src="${esc(book.cover)}" alt="" loading="lazy"></div>`;
  }
  const seed = hash(book.title + book.authors);
  const options = PALETTES[book.subject] || ALL_PALETTES;
  const [bg, ink, accent] = options[seed % options.length];
  const len = book.title.length;
  const size = len > 58 ? 't-xlong' : len > 30 ? 't-long' : len < 12 ? 't-short' : '';
  return `
    <div class="cover pat-${seed % 4} ${size}" style="--c-bg:${bg};--c-ink:${ink};--c-acc:${accent}" aria-hidden="true">
      <span class="c-subj">${esc(book.subject || 'Books')}</span>
      <span class="c-rule"></span>
      <span class="c-title">${esc(book.title)}</span>
      <span class="c-foot">
        <span class="c-auth">${esc(shortAuthors(book.authors))}</span>
        ${book.edition ? `<span class="c-ed">${esc(book.edition)}</span>` : ''}
      </span>
    </div>`;
}

export function formatBadge(format) {
  return format === 'pdf'
    ? `<span class="fmt-badge pdf">${icons.file}PDF</span>`
    : `<span class="fmt-badge">${icons.book}Print</span>`;
}

/* ---------- Book card ---------- */
/** The format a quick-add button adds: print while in stock, otherwise the PDF. */
export function defaultFormat(b) {
  if (b.stock > 0) return 'print';
  return b.hasPdf ? 'pdf' : null;
}

export function bookCard(b) {
  const url = `/book.html?id=${b.id}`;
  const format = defaultFormat(b);
  const badge = b.stock > 0 ? '' : b.hasPdf
    ? '<span class="badge badge-dark">PDF only</span>'
    : '<span class="badge badge-soldout">Sold out</span>';
  const meta = [b.edition, b.year].filter(Boolean).join(' · ');

  return `
    <article class="book-card">
      <div class="book-media">
        <a href="${url}" tabindex="-1" aria-hidden="true">${coverHTML(b)}</a>
        ${badge}
        ${format ? `<button class="quick-add" type="button" data-add="${b.id}" data-format="${format}" data-title="${esc(b.title)}" data-stock="${b.stock}" aria-label="Add the ${FORMAT_LABEL[format]} edition of ${esc(b.title)} to cart" title="Add ${FORMAT_LABEL[format]} edition to cart">${icons.plus}</button>` : ''}
      </div>
      <div class="book-info">
        <h3><a href="${url}">${esc(b.title)}</a></h3>
        <p class="by">${esc(shortAuthors(b.authors))}</p>
        ${meta ? `<p class="meta">${esc(meta)}</p>` : ''}
        <div class="price-row">
          <span class="price">${money(b.printCents)}</span>
          ${b.hasPdf ? `<span class="pdf-price">${icons.file}PDF ${money(b.pdfCents)}</span>` : ''}
        </div>
      </div>
    </article>`;
}

export function skeletonCards(n = 4) {
  return Array.from({ length: n }, () => `
    <div class="book-card skeleton-card" aria-hidden="true">
      <div class="book-media"></div>
      <div class="skeleton skeleton-line" style="width:85%"></div>
      <div class="skeleton skeleton-line" style="width:55%"></div>
      <div class="skeleton skeleton-line" style="width:35%"></div>
    </div>`).join('');
}

export function emptyState({ icon = icons.search, title, text = '', action = '' }) {
  return `
    <div class="empty">
      <div class="ico">${icon}</div>
      <h3>${esc(title)}</h3>
      ${text ? `<p>${esc(text)}</p>` : ''}
      ${action}
    </div>`;
}

const STATUS_STYLES = {
  pending: 'badge-warning',
  processing: 'badge-info',
  shipped: 'badge-info',
  delivered: 'badge-success',
  cancelled: 'badge-danger',
};
/** PDF-only orders are finished the moment they are paid, so "delivered" reads as "Complete". */
export function statusBadge(status, { digitalOnly = false } = {}) {
  const label = digitalOnly && status === 'delivered' ? 'Complete' : status.charAt(0).toUpperCase() + status.slice(1);
  return `<span class="badge ${STATUS_STYLES[status] || 'badge-neutral'}">${esc(label)}</span>`;
}

export function setLoading(button, loading) {
  button.classList.toggle('is-loading', loading);
  button.disabled = loading;
}

export function showFormError(el, message) {
  el.textContent = message || '';
  el.classList.toggle('show', Boolean(message));
}

/** Adds a book to the cart in one format, respecting print stock. Returns true when added. */
export function addToCart({ id, title, stock }, format, quantity = 1) {
  const view = { href: '/cart.html', label: 'View cart' };
  if (format === 'pdf') {
    if (cart.quantityOf(id, 'pdf')) {
      toast('The PDF edition is already in your cart.', { action: view });
      return false;
    }
    cart.add(id, 'pdf', 1);
    toast(`PDF edition of ${title} added to cart`, { type: 'success', action: view });
    return true;
  }
  const inCart = cart.quantityOf(id, 'print');
  if (inCart + quantity > stock) {
    const left = Math.max(0, stock - inCart);
    toast(left ? `Only ${left} more print ${left === 1 ? 'copy' : 'copies'} available.` : `You already have all ${stock} print copies in your cart.`, { type: 'error' });
    return false;
  }
  cart.add(id, 'print', quantity);
  toast(`${title} added to cart`, { type: 'success', action: view });
  return true;
}

/* ---------- PDF downloads ---------- */
export async function downloadPdf(itemId, button) {
  if (button) setLoading(button, true);
  try {
    const res = await fetch(`/api/library/${itemId}/download`, { credentials: 'same-origin' });
    if (!res.ok) {
      const data = await res.json().catch(() => ({}));
      if (res.status === 401) session.set(null);
      throw new Error(data.error || `Download failed (${res.status}).`);
    }
    const blob = await res.blob();
    const name = /filename="([^"]+)"/.exec(res.headers.get('Content-Disposition') || '')?.[1] || 'book.pdf';
    const url = URL.createObjectURL(blob);
    const link = Object.assign(document.createElement('a'), { href: url, download: name });
    document.body.append(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30_000);
    toast('Your download has started.', { type: 'success' });
  } catch (err) {
    toast(err.message, { type: 'error' });
  } finally {
    if (button) setLoading(button, false);
  }
}

/* ---------- Toasts ---------- */
let toastStack;
export function toast(message, { type = 'info', action, duration = 3400 } = {}) {
  if (!toastStack) {
    toastStack = document.createElement('div');
    toastStack.className = 'toast-stack';
    toastStack.setAttribute('role', 'status');
    toastStack.setAttribute('aria-live', 'polite');
    document.body.append(toastStack);
  }
  const el = document.createElement('div');
  el.className = `toast ${type}`;
  const icon = type === 'success' ? icons.check : type === 'error' ? icons.alert : icons.info;
  el.innerHTML = `<span class="ico">${icon}</span><span>${esc(message)}${
    action ? `<a href="${esc(action.href)}">${esc(action.label)}</a>` : ''}</span>`;
  toastStack.append(el);
  setTimeout(() => {
    el.classList.add('out');
    el.addEventListener('animationend', () => el.remove(), { once: true });
  }, duration);
}

/* ---------- Header & footer ---------- */
const NAV = [
  { href: '/shop.html', label: 'All books', subject: '' },
  ...SUBJECTS.map((s) => ({ href: `/shop.html?subject=${encodeURIComponent(s)}`, label: s, subject: s })),
];

function navLinks() {
  const onShop = /^\/shop(\.html)?$/.test(location.pathname);
  const subject = param('subject') || '';
  const program = param('program');
  return NAV.map((n) => {
    const active = onShop && !program && n.subject === subject;
    return `<a href="${n.href}" class="${active ? 'active' : ''}" ${active ? 'aria-current="page"' : ''}>${esc(n.label)}</a>`;
  }).join('');
}

function accountMenu(user) {
  if (!user) {
    return `<a class="icon-btn" href="/login.html" aria-label="Sign in" title="Sign in">${icons.user}</a>`;
  }
  return `
    <div class="dropdown" id="account-dropdown">
      <button class="icon-btn" type="button" aria-haspopup="true" aria-expanded="false" aria-label="Account menu" title="Account">${icons.user}</button>
      <div class="dropdown-menu" role="menu">
        <div class="who"><strong>${esc(user.name)}</strong><span>${esc(user.email)}</span></div>
        <a href="/library.html" role="menuitem">${icons.library} My library</a>
        <a href="/orders.html" role="menuitem">${icons.box} My orders</a>
        ${user.isAdmin ? `<a href="/admin.html" role="menuitem">${icons.dashboard} Admin dashboard</a>` : ''}
        <button type="button" data-logout role="menuitem">${icons.logout} Sign out</button>
      </div>
    </div>`;
}

function mobileAccountLinks(user) {
  if (!user) return '<a href="/login.html">Sign in</a><a href="/register.html">Create account</a>';
  return `<a href="/library.html">My library</a><a href="/orders.html">My orders</a>${user.isAdmin ? '<a href="/admin.html">Admin dashboard</a>' : ''}<a href="#" data-logout>Sign out</a>`;
}

const logoHTML = () =>
  `<a class="logo" href="/" aria-label="${esc(STORE_NAME)} home"><span class="logo-mark">${icons.logo}</span><span class="logo-word">H&amp;M <em>Collective</em></span></a>`;

function renderHeader() {
  const user = session.user;
  const header = document.createElement('header');
  header.className = 'site-header';
  header.innerHTML = `
    <div class="container nav">
      ${logoHTML()}
      <form class="nav-search" action="/shop.html" role="search">
        ${icons.search}
        <input type="search" name="q" placeholder="Search by title, author or topic" aria-label="Search books" value="${esc(param('q') || '')}">
      </form>
      <div class="nav-actions">
        <a class="icon-btn library-link" href="/library.html" aria-label="My library" title="My library">${icons.library}</a>
        <span id="account-slot">${accountMenu(user)}</span>
        <a class="icon-btn" href="/cart.html" aria-label="Cart" title="Cart">${icons.bag}<span class="cart-badge" id="cart-badge"></span></a>
        <button class="icon-btn menu-toggle" type="button" id="menu-toggle" aria-label="Open menu" aria-expanded="false">${icons.menu}</button>
      </div>
    </div>
    <nav class="subnav" aria-label="Subjects"><div class="container subnav-inner">${navLinks()}</div></nav>
    <div class="mobile-nav" id="mobile-nav">
      <form action="/shop.html" role="search"><input class="input" type="search" name="q" placeholder="Search books" aria-label="Search books"></form>
      ${PROGRAMS.map((p) => `<a href="/shop.html?program=${p.key}">Recommended for ${esc(p.name)}</a>`).join('')}
      <span id="mobile-account">${mobileAccountLinks(user)}</span>
    </div>`;

  const announce = document.createElement('div');
  announce.className = 'announce';
  announce.innerHTML = '<span class="ann">Free shipping on print orders over <strong>$100</strong></span><span class="sep">·</span><span class="ann">PDF editions download instantly</span><span class="sep">·</span><span class="ann">Code <strong>WELCOME10</strong> for 10% off</span>';

  document.getElementById('site-header').replaceWith(announce, header);

  header.querySelector('#menu-toggle').addEventListener('click', (e) => {
    const nav = header.querySelector('#mobile-nav');
    const open = nav.classList.toggle('open');
    e.currentTarget.setAttribute('aria-expanded', String(open));
    e.currentTarget.innerHTML = open ? icons.close : icons.menu;
  });

  // Keep the active subject visible in the scrolling subject bar.
  header.querySelector('.subnav a.active')?.scrollIntoView({ block: 'nearest', inline: 'center' });
}

function refreshAccount() {
  const user = session.user;
  const slot = document.getElementById('account-slot');
  if (slot) slot.innerHTML = accountMenu(user);
  const mobile = document.getElementById('mobile-account');
  if (mobile) mobile.innerHTML = mobileAccountLinks(user);
}

function renderFooter() {
  const slot = document.getElementById('site-footer');
  if (!slot) return;
  const footer = document.createElement('footer');
  footer.className = 'site-footer';
  footer.innerHTML = `
    <div class="container">
      <div class="footer-grid">
        <div class="footer-about">
          ${logoHTML()}
          <p>An independent bookshop for students and curious readers: course books for computer science, mathematics, physics and engineering, popular science, and a little fiction. Print copies delivered to your door, PDF editions ready to download.</p>
        </div>
        <div>
          <h4>Subjects</h4>
          <ul>${SUBJECTS.map((s) => `<li><a href="/shop.html?subject=${encodeURIComponent(s)}">${esc(s)}</a></li>`).join('')}</ul>
        </div>
        <div>
          <h4>By degree</h4>
          <ul>${PROGRAMS.map((p) => `<li><a href="/shop.html?program=${p.key}">${esc(p.name)}</a></li>`).join('')}</ul>
        </div>
        <div>
          <h4>Account</h4>
          <ul>
            <li><a href="/library.html">My library</a></li>
            <li><a href="/orders.html">My orders</a></li>
            <li><a href="/cart.html">Cart</a></li>
            <li><a href="/login.html">Sign in</a></li>
            <li><a href="/register.html">Create account</a></li>
          </ul>
        </div>
      </div>
      <div class="footer-bottom">
        <span>© ${new Date().getFullYear()} ${esc(STORE_NAME)}. All rights reserved.</span>
        <span>Built with HTML, CSS, JavaScript &amp; Python</span>
      </div>
    </div>`;
  slot.replaceWith(footer);
}

function updateCartBadge(bump = false) {
  const badge = document.getElementById('cart-badge');
  if (!badge) return;
  const count = cart.count();
  badge.textContent = count > 99 ? '99+' : String(count);
  badge.classList.toggle('show', count > 0);
  if (bump && count > 0) {
    badge.classList.remove('bump');
    void badge.offsetWidth; // restart the animation
    badge.classList.add('bump');
  }
}

/* ---------- Page bootstrap ---------- */
let initialised = false;

/** Call once at the top of every page script. */
export function initLayout() {
  if (initialised) return;
  initialised = true;

  renderHeader();
  renderFooter();
  updateCartBadge();

  window.addEventListener('cart:change', () => updateCartBadge(true));
  window.addEventListener('session:change', refreshAccount);
  window.addEventListener('storage', (e) => {
    if (e.key === 'hmc:user') refreshAccount();
  });

  document.addEventListener('click', async (e) => {
    // Account dropdown
    const dropdown = document.getElementById('account-dropdown');
    if (dropdown) {
      const toggle = e.target.closest('#account-dropdown > button');
      if (toggle) {
        const open = dropdown.classList.toggle('open');
        toggle.setAttribute('aria-expanded', String(open));
      } else if (!e.target.closest('#account-dropdown')) {
        dropdown.classList.remove('open');
      }
    }

    // Sign out
    if (e.target.closest('[data-logout]')) {
      e.preventDefault();
      await session.logout();
      toast('You have been signed out.');
      if (/\/(orders|order|admin|checkout|library)(\.html)?$/.test(location.pathname)) location.href = '/';
    }

    // Quick-add buttons on book cards
    const add = e.target.closest('[data-add]');
    if (add) {
      addToCart(
        { id: Number(add.dataset.add), title: add.dataset.title, stock: Number(add.dataset.stock) },
        add.dataset.format,
      );
    }

    // PDF download buttons (library, order and book pages)
    const download = e.target.closest('[data-download]');
    if (download) downloadPdf(Number(download.dataset.download), download);
  });

  document.addEventListener('keydown', (e) => {
    if (e.key === 'Escape') document.getElementById('account-dropdown')?.classList.remove('open');
  });

  // Swap in a placeholder for any cover image that fails to load.
  document.addEventListener('error', (e) => {
    const img = e.target;
    if (img instanceof HTMLImageElement && !img.dataset.fallback) {
      img.dataset.fallback = '1';
      img.src = PLACEHOLDER_IMG;
    }
  }, true);

  // Make sure the cached user still has a valid session on the server.
  session.refresh();
}

/** Redirects to sign in when needed. Resolves with the user, or null if redirected. */
export async function requireUser({ admin = false } = {}) {
  const user = await session.refresh();
  if (!user) {
    const next = encodeURIComponent(location.pathname + location.search);
    location.replace(`/login.html?next=${next}`);
    return null;
  }
  if (admin && !user.isAdmin) return { ...user, forbidden: true };
  return user;
}

/** Only allow redirects to pages on this site. */
export function safeNext(fallback = '/') {
  const next = param('next');
  return next && next.startsWith('/') && !next.startsWith('//') && !next.startsWith('/\\') ? next : fallback;
}
