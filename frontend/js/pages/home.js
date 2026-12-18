import { api } from '../api.js';
import {
  initLayout, icons, esc, bookCard, coverHTML, skeletonCards, emptyState, setLoading, toast, PROGRAMS,
} from '../ui.js';

initLayout();

const perks = [
  { icon: icons.truck, title: 'Free shipping on print', text: 'Print orders over $100 ship free. Tracked delivery to your door.' },
  { icon: icons.download, title: 'Instant PDF editions', text: 'Pay once and download from your library whenever you need it.' },
  { icon: icons.cap, title: 'Picked for your degree', text: 'Core texts recommended across BS Computer Science, Maths, Physics and Engineering.' },
];

const point = (id, icon, text) => {
  document.getElementById(id).innerHTML = `${icon}${esc(text)}`;
};
point('hp-truck', icons.truck, 'Free shipping over $100');
point('hp-file', icons.file, 'PDF editions');
point('hp-cap', icons.cap, 'Curated by degree');
document.getElementById('arrow-nf').outerHTML = icons.arrow;
document.getElementById('arrow-fi').outerHTML = icons.arrow;

document.getElementById('perks').innerHTML = perks
  .map((p) => `
    <div class="perk">
      <div class="ico">${p.icon}</div>
      <div><h3>${esc(p.title)}</h3><p>${esc(p.text)}</p></div>
    </div>`)
  .join('');

/* ---------- One row of books per degree ---------- */
const rows = document.getElementById('program-rows');
rows.innerHTML = PROGRAMS.map((p) => `
  <section class="section container">
    <div class="section-head">
      <div>
        <span class="eyebrow">${esc(p.name)}</span>
        <h2>Most recommended for ${esc(p.short)}</h2>
      </div>
      <a class="link-arrow" href="/shop.html?program=${p.key}">See the full list ${icons.arrow}</a>
    </div>
    <div class="book-grid row" id="row-${p.key}">${skeletonCards(6)}</div>
  </section>`).join('');

async function fillGrid(el, path) {
  el.innerHTML = skeletonCards(6);
  try {
    const { books } = await api(path);
    el.innerHTML = books.length
      ? books.map(bookCard).join('')
      : emptyState({ icon: icons.book, title: 'No books here yet' });
    return books;
  } catch (err) {
    el.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load books', text: err.message });
    return [];
  }
}

async function loadDegrees() {
  const grid = document.getElementById('degree-grid');
  let counts = {};
  try {
    const { programs } = await api('/programs');
    counts = Object.fromEntries(programs.map((p) => [p.key, p.count]));
  } catch { /* tiles still work without counts */ }
  grid.innerHTML = PROGRAMS.map((p) => `
    <a class="degree-tile tile-${p.key}" href="/shop.html?program=${p.key}">
      <span class="ico">${p.icon}</span>
      <span><small>Reading list</small><strong>${esc(p.name)}</strong></span>
      <span class="count"><span>${counts[p.key] ? `${counts[p.key]} books` : 'Browse books'}</span>${icons.arrow}</span>
    </a>`).join('');
}

async function loadHero() {
  try {
    const { books } = await api('/books?featured=1&limit=60');
    // One well-known title from each of five subjects makes a varied shelf.
    const wanted = ['Mathematics', 'Computer Science', 'Physics', 'Engineering', 'Non-fiction'];
    const picks = wanted.map((s) => books.find((b) => b.subject === s)).filter(Boolean);
    document.getElementById('hero-books').innerHTML = picks
      .map((b) => `<a href="/book.html?id=${b.id}" aria-label="${esc(b.title)}">${coverHTML(b)}</a>`)
      .join('');
  } catch {
    document.querySelector('.hero-shelf').hidden = true;
  }
}

document.getElementById('newsletter-form').addEventListener('submit', async (e) => {
  e.preventDefault();
  const form = e.currentTarget;
  const button = form.querySelector('button');
  const note = document.getElementById('newsletter-note');
  setLoading(button, true);
  try {
    const email = form.elements.namedItem('email').value;
    const { message } = await api('/newsletter', { method: 'POST', body: { email } });
    note.textContent = `${message} Use code WELCOME10 at checkout.`;
    form.reset();
  } catch (err) {
    note.textContent = err.message;
    toast(err.message, { type: 'error' });
  } finally {
    setLoading(button, false);
  }
});

loadHero();
loadDegrees();
PROGRAMS.forEach((p) => fillGrid(document.getElementById(`row-${p.key}`), `/books?program=${p.key}&limit=6`));
fillGrid(document.getElementById('nonfiction-grid'), `/books?subject=${encodeURIComponent('Non-fiction')}&featured=1&limit=6`);
fillGrid(document.getElementById('fiction-grid'), '/books?subject=Fiction&limit=6');
