import { api } from '../api.js';
import {
  initLayout, requireUser, icons, esc, money, formatDate, statusBadge, emptyState, coverHTML,
} from '../ui.js';

initLayout();

const list = document.getElementById('order-list');

function kind(o) {
  if (o.hasPrint && o.hasDigital) return 'Print + PDF';
  return o.hasDigital ? 'PDF' : 'Print';
}

function cardHTML(o) {
  const items = o.items || [];
  const titles = items.map((i) => i.title).join(' · ');
  return `
    <a class="order-card" href="/order.html?id=${o.id}">
      <div class="stack" aria-hidden="true">${items.slice(0, 3).map(coverHTML).join('')}</div>
      <div>
        <div class="top"><h3>Order #${o.id}</h3>${statusBadge(o.status, { digitalOnly: !o.hasPrint })}</div>
        <div class="titles">${esc(titles)}</div>
        <div class="meta">${formatDate(o.createdAt)} · ${o.itemCount} item${o.itemCount === 1 ? '' : 's'} · ${kind(o)}</div>
      </div>
      <div class="amount">${money(o.totalCents)}<small>View details →</small></div>
    </a>`;
}

async function load() {
  const user = await requireUser();
  if (!user) return;

  list.innerHTML = '<div class="skeleton" style="height:112px; border-radius:18px"></div>'.repeat(3);
  try {
    const { orders } = await api('/orders');
    document.getElementById('orders-subtitle').textContent = orders.length
      ? `You have placed ${orders.length} order${orders.length === 1 ? '' : 's'}.`
      : 'Track your print deliveries and find past purchases.';

    list.innerHTML = orders.length
      ? orders.map(cardHTML).join('')
      : emptyState({
          icon: icons.box,
          title: 'No orders yet',
          text: 'When you buy a book, in print or as a PDF, it will show up here.',
          action: '<a class="btn btn-primary" href="/shop.html">Browse books</a>',
        });
  } catch (err) {
    list.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load your orders', text: err.message });
  }
}

load();
