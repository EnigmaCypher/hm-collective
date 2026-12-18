import { api } from '../api.js';
import {
  initLayout, requireUser, icons, esc, money, param, formatDate, statusBadge, emptyState, coverHTML,
  shortAuthors, formatBadge, STORE_NAME,
} from '../ui.js';
import { totalsHTML } from '../summary.js';

initLayout();

const view = document.getElementById('order-view');
const STEPS = ['pending', 'processing', 'shipped', 'delivered'];
const LABELS = { pending: 'Order placed', processing: 'Packing', shipped: 'Shipped', delivered: 'Delivered' };

function timeline(status) {
  const reached = STEPS.indexOf(status);
  return `<div class="timeline">${STEPS.map((s, i) =>
    `<div class="step ${i <= reached ? 'done' : ''}">${LABELS[s]}</div>`).join('')}</div>`;
}

function itemHTML(i) {
  const title = i.bookId ? `<a href="/book.html?id=${i.bookId}">${esc(i.title)}</a>` : esc(i.title);
  const unit = i.format === 'pdf' ? money(i.priceCents) : `${money(i.priceCents)} × ${i.quantity}`;
  return `
    <div class="order-item">
      <div class="thumb">${coverHTML(i)}</div>
      <div>
        <div class="t">${title}</div>
        <div class="q">${formatBadge(i.format)}<span>${esc(shortAuthors(i.authors))}${i.edition ? ` · ${esc(i.edition)}` : ''}</span></div>
      </div>
      <div class="right">
        <div class="q">${unit}</div>
        <strong>${money(i.priceCents * i.quantity)}</strong>
        ${i.downloadable ? `<button class="btn btn-primary btn-sm" type="button" data-download="${i.itemId}">${icons.download} Download</button>` : ''}
      </div>
    </div>`;
}

function banner(order, user) {
  const name = (order.shipping?.fullName || user.name).split(' ')[0];
  const text = order.hasPrint && order.hasDigital
    ? 'Your PDFs are ready to download below, and we’re preparing your print books for shipping.'
    : order.hasDigital
      ? 'Your PDFs are ready to download below, and they’ll stay in My library.'
      : `We’ve received order #${order.id} and will start preparing your books right away.`;
  return `
    <div class="success-banner">
      <div class="ico">${icons.check}</div>
      <div>
        <h2>Thank you, ${esc(name)}! Your order is confirmed.</h2>
        <p>${text}</p>
      </div>
    </div>`;
}

function statusPanel(order) {
  if (order.status === 'cancelled') {
    return `
      <section class="panel">
        <h2>Status</h2>
        <p class="muted">This order was cancelled.${order.hasPrint ? ' Print copies went back into stock.' : ''}${order.hasDigital ? ' Its PDF downloads are no longer available.' : ''}</p>
      </section>`;
  }
  if (!order.hasPrint) return '';
  return `
    <section class="panel">
      <h2>Print delivery</h2>
      ${timeline(order.status)}
    </section>`;
}

function render(order, user, justPlaced) {
  document.title = `Order #${order.id} — ${STORE_NAME}`;
  document.getElementById('crumb-current').textContent = `Order #${order.id}`;
  const s = order.shipping;
  const digitalOnly = !order.hasPrint;

  view.innerHTML = `
    ${justPlaced ? banner(order, user) : ''}

    <div class="admin-head">
      <div class="page-head" style="margin:0">
        <h1>Order #${order.id}</h1>
        <p>Placed on ${formatDate(order.createdAt)}</p>
      </div>
      ${statusBadge(order.status, { digitalOnly })}
    </div>

    <div class="order-detail-grid">
      <div>
        ${statusPanel(order)}
        <section class="panel">
          <h2>Books</h2>
          <div class="order-items">${order.items.map(itemHTML).join('')}</div>
        </section>
        ${order.hasDigital && order.status !== 'cancelled' ? `
          <p class="hint" style="margin-top:12px">PDFs are licensed to you for personal use. You can download them again any time from <a href="/library.html" style="text-decoration:underline">My library</a>.</p>` : ''}
      </div>
      <aside>
        <section class="panel">
          <h2>Summary</h2>
          ${totalsHTML(order)}
        </section>
        ${s ? `
        <section class="panel">
          <h2>Shipping to</h2>
          <p class="address">
            <strong>${esc(s.fullName)}</strong><br>
            ${esc(s.address)}<br>
            ${esc(s.city)}, ${esc(s.postalCode)}<br>
            ${esc(s.country)}<br>
            ${esc(s.phone)}
          </p>
        </section>` : ''}
        <section class="panel">
          <h2>Payment</h2>
          <p class="address">${esc(order.paymentMethod)}</p>
        </section>
        <a class="btn btn-secondary btn-block" href="/shop.html" style="margin-top:20px">Continue browsing</a>
      </aside>
    </div>`;
}

async function load() {
  const user = await requireUser();
  if (!user) return;
  const id = Number(param('id'));
  try {
    if (!Number.isInteger(id) || id < 1) throw Object.assign(new Error('Order not found.'), { status: 404 });
    const { order } = await api(`/orders/${id}`);
    render(order, user, param('placed') === '1');
  } catch (err) {
    view.innerHTML = emptyState({
      icon: icons.box,
      title: err.status === 404 ? 'Order not found' : 'Could not load this order',
      text: err.status === 404 ? 'We couldn’t find that order in your account.' : err.message,
      action: '<a class="btn btn-primary" href="/orders.html">Back to my orders</a>',
    });
  }
}

load();
