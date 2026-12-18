import { api } from '../api.js';
import {
  initLayout, icons, esc, bookCard, skeletonCards, emptyState, PROGRAMS, STORE_NAME,
} from '../ui.js';

initLayout();

const grid = document.getElementById('book-grid');
const els = {
  q: document.getElementById('f-q'),
  programs: document.getElementById('f-programs'),
  subjects: document.getElementById('f-subjects'),
  formats: document.getElementById('f-formats'),
  min: document.getElementById('f-min'),
  max: document.getElementById('f-max'),
  sort: document.getElementById('f-sort'),
  count: document.getElementById('result-count'),
  chips: document.getElementById('active-chips'),
  eyebrow: document.getElementById('shop-eyebrow'),
  title: document.getElementById('shop-title'),
  subtitle: document.getElementById('shop-subtitle'),
  filters: document.getElementById('filters'),
  toggle: document.getElementById('filters-toggle'),
};

const FORMATS = [
  { key: '', label: 'Any format' },
  { key: 'pdf', label: 'PDF edition available' },
  { key: 'print', label: 'Print in stock' },
];
const PROGRAM_BY_KEY = Object.fromEntries(PROGRAMS.map((p) => [p.key, p]));

// The URL is the single source of truth for filters, so results are shareable and bookmarkable.
const FILTER_KEYS = ['q', 'program', 'subject', 'format', 'min', 'max', 'sort'];

function readFilters() {
  const params = new URLSearchParams(location.search);
  const f = Object.fromEntries(FILTER_KEYS.map((k) => [k, (params.get(k) || '').trim()]));
  if (!PROGRAM_BY_KEY[f.program]) f.program = '';
  return f;
}

function writeFilters(next, { replace = false } = {}) {
  const params = new URLSearchParams();
  for (const k of FILTER_KEYS) if (next[k]) params.set(k, next[k]);
  const qs = params.toString();
  // Typing in the search box replaces the history entry so Back isn't one letter at a time.
  history[replace ? 'replaceState' : 'pushState'](null, '', qs ? `?${qs}` : location.pathname);
  load();
}

function update(changes, options) {
  writeFilters({ ...readFilters(), ...changes }, options);
}

let subjects = [];
let programCounts = {};

async function loadFacets() {
  const [s, p] = await Promise.allSettled([api('/subjects'), api('/programs')]);
  subjects = s.status === 'fulfilled' ? s.value.subjects : [];
  programCounts = p.status === 'fulfilled' ? Object.fromEntries(p.value.programs.map((x) => [x.key, x.count])) : {};
  renderFacets(readFilters());
}

const option = (attr, value, label, active, count) => `
  <button type="button" ${attr}="${esc(value)}" class="${active ? 'active' : ''}" aria-pressed="${active}">
    <span>${esc(label)}</span>${count !== undefined ? `<span class="count">${count}</span>` : ''}
  </button>`;

function renderFacets(f) {
  const total = subjects.reduce((n, s) => n + s.count, 0);
  els.subjects.innerHTML = [
    option('data-subject', '', 'All subjects', !f.subject, total || undefined),
    ...subjects.map((s) => option('data-subject', s.name, s.name, s.name.toLowerCase() === f.subject.toLowerCase(), s.count)),
  ].join('');
  els.programs.innerHTML = [
    option('data-program', '', 'Any degree', !f.program),
    ...PROGRAMS.map((p) => option('data-program', p.key, p.name, p.key === f.program, programCounts[p.key])),
  ].join('');
  els.formats.innerHTML = FORMATS.map((x) => option('data-format', x.key, x.label, x.key === f.format)).join('');
}

/** Keep the subject bar in the header in step with the current filters. */
function syncSubnav(f) {
  document.querySelectorAll('.subnav a').forEach((a) => {
    const subject = new URL(a.href).searchParams.get('subject') || '';
    const active = !f.program && subject.toLowerCase() === f.subject.toLowerCase();
    a.classList.toggle('active', active);
    if (active) a.setAttribute('aria-current', 'page');
    else a.removeAttribute('aria-current');
  });
}

function describe(f) {
  const program = PROGRAM_BY_KEY[f.program];
  if (program) {
    return {
      eyebrow: 'Reading list',
      title: `Recommended for ${program.name}`,
      subtitle: `The core texts for a ${program.name} degree first, then the books from other subjects that its courses lean on${f.subject ? `, filtered to ${f.subject}` : ''}.`,
    };
  }
  if (f.q) {
    return {
      eyebrow: 'Search',
      title: 'Search results',
      subtitle: `Books matching “${f.q}”${f.subject ? ` in ${f.subject}` : ''}.`,
    };
  }
  if (f.subject) {
    return { eyebrow: 'Subject', title: f.subject, subtitle: `Every ${f.subject.toLowerCase()} book on our shelves.` };
  }
  return { eyebrow: 'Catalogue', title: 'All books', subtitle: 'Every book on our shelves, in print and PDF.' };
}

function syncControls(f) {
  els.q.value = f.q;
  els.min.value = f.min;
  els.max.value = f.max;
  els.sort.value = f.sort || 'recommended';

  const text = describe(f);
  els.eyebrow.textContent = text.eyebrow;
  els.title.textContent = text.title;
  els.subtitle.textContent = text.subtitle;
  document.title = `${text.title} — ${STORE_NAME}`;

  const chips = [];
  if (f.q) chips.push(['q', `“${f.q}”`]);
  if (f.program) chips.push(['program', PROGRAM_BY_KEY[f.program].name]);
  if (f.subject) chips.push(['subject', f.subject]);
  if (f.format) chips.push(['format', FORMATS.find((x) => x.key === f.format)?.label || f.format]);
  if (f.min) chips.push(['min', `From $${f.min}`]);
  if (f.max) chips.push(['max', `Up to $${f.max}`]);
  els.chips.innerHTML = chips
    .map(([key, label]) => `<span class="chip">${esc(label)}<button type="button" data-clear="${key}" aria-label="Remove filter ${esc(label)}">${icons.close}</button></span>`)
    .join('');

  els.toggle.innerHTML = `${icons.filter} Filters${chips.length ? ` (${chips.length})` : ''}`;
  renderFacets(f);
  syncSubnav(f);
}

let requestId = 0;

async function load() {
  const f = readFilters();
  syncControls(f);
  grid.innerHTML = skeletonCards(8);
  els.count.textContent = '';

  const params = new URLSearchParams();
  for (const k of FILTER_KEYS) if (f[k]) params.set(k, f[k]);

  const id = ++requestId;
  try {
    const { books } = await api(`/books?${params}`);
    if (id !== requestId) return; // a newer search has started
    els.count.textContent = `${books.length} book${books.length === 1 ? '' : 's'}`;
    grid.innerHTML = books.length
      ? books.map(bookCard).join('')
      : emptyState({
          icon: icons.book,
          title: 'No books found',
          text: 'Try another search, or clear your filters to see the whole catalogue.',
          action: '<button class="btn btn-primary" type="button" data-reset>Clear filters</button>',
        });
  } catch (err) {
    if (id !== requestId) return;
    grid.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load books', text: err.message });
  }
}

/* ---------- Events ---------- */
let searchTimer;
els.q.addEventListener('input', () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => update({ q: els.q.value.trim() }, { replace: true }), 300);
});

els.sort.addEventListener('change', () => update({ sort: els.sort.value === 'recommended' ? '' : els.sort.value }));

function applyPrice() {
  const clean = (v) => (v === '' || Number(v) < 0 ? '' : String(Math.floor(Number(v))));
  update({ min: clean(els.min.value), max: clean(els.max.value) });
}
document.getElementById('f-price').addEventListener('submit', (e) => {
  e.preventDefault();
  applyPrice();
});
els.min.addEventListener('change', applyPrice);
els.max.addEventListener('change', applyPrice);

els.filters.addEventListener('click', (e) => {
  const btn = e.target.closest('[data-subject], [data-program], [data-format]');
  if (!btn) return;
  if ('subject' in btn.dataset) update({ subject: btn.dataset.subject });
  else if ('program' in btn.dataset) update({ program: btn.dataset.program });
  else update({ format: btn.dataset.format });
});

els.chips.addEventListener('click', (e) => {
  const btn = e.target.closest('[data-clear]');
  if (btn) update({ [btn.dataset.clear]: '' });
});

function resetAll() {
  writeFilters({});
}
document.getElementById('f-reset').addEventListener('click', resetAll);
grid.addEventListener('click', (e) => {
  if (e.target.closest('[data-reset]')) resetAll();
});

els.toggle.addEventListener('click', () => {
  const open = els.filters.classList.toggle('open');
  els.toggle.setAttribute('aria-expanded', String(open));
});

// The subject bar in the header links to this page; stay on it without a full reload.
document.addEventListener('click', (e) => {
  const link = e.target.closest('.subnav a');
  if (!link || e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return;
  e.preventDefault();
  const subject = new URL(link.href).searchParams.get('subject') || '';
  writeFilters({ subject });
});

window.addEventListener('popstate', load);

loadFacets();
load();
