import { api } from '../api.js';
import {
  initLayout, requireUser, icons, esc, formatDate, emptyState, coverHTML, shortAuthors, skeletonCards,
} from '../ui.js';

initLayout();

const grid = document.getElementById('library-grid');

function cardHTML(b) {
  const cover = coverHTML(b);
  return `
    <article class="library-card">
      <div class="book-media">${b.bookId ? `<a href="/book.html?id=${b.bookId}" tabindex="-1" aria-hidden="true">${cover}</a>` : cover}</div>
      <div>
        <h3>${b.bookId ? `<a href="/book.html?id=${b.bookId}">${esc(b.title)}</a>` : esc(b.title)}</h3>
        <p class="by">${esc(shortAuthors(b.authors))}${b.edition ? ` · ${esc(b.edition)}` : ''}</p>
        <p class="meta">Bought ${formatDate(b.boughtAt)} · <a href="/order.html?id=${b.orderId}">Order #${b.orderId}</a></p>
      </div>
      <button class="btn btn-primary btn-sm" type="button" data-download="${b.itemId}">${icons.download} Download PDF</button>
    </article>`;
}

async function load() {
  const user = await requireUser();
  if (!user) return;

  grid.innerHTML = skeletonCards(4);
  try {
    const { books } = await api('/library');
    document.getElementById('library-subtitle').textContent = books.length
      ? `${books.length} PDF edition${books.length === 1 ? '' : 's'}, ready to download.`
      : 'Every PDF edition you buy will be here, ready to download.';

    if (books.length) {
      const info = document.getElementById('library-info');
      info.innerHTML = `${icons.info}<span>Each PDF is licensed to <strong>${esc(user.name)}</strong> for personal use and stamped with your name and order number. Download it as often as you like, on any device you sign in on.</span>`;
      info.hidden = false;
    }

    grid.innerHTML = books.length
      ? books.map(cardHTML).join('')
      : emptyState({
          icon: icons.library,
          title: 'Your library is empty',
          text: 'Choose the PDF edition when you buy a book and it will appear here as soon as you pay.',
          action: '<a class="btn btn-primary" href="/shop.html?format=pdf">Browse PDF editions</a>',
        });
  } catch (err) {
    grid.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load your library', text: err.message });
  }
}

load();
