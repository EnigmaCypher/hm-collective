import { api } from '../api.js';
import { cart, MAX_QTY } from '../cart.js';
import {
  initLayout, icons, esc, money, emptyState, toast, setLoading, coverHTML, shortAuthors, formatBadge,
} from '../ui.js';
import { totalsHTML, shippingProgressHTML } from '../summary.js';

initLayout();

const view = document.getElementById('cart-view');
const subtitle = document.getElementById('cart-subtitle');
let couponMessage = null; // { ok: boolean, text: string }

function renderEmpty() {
  subtitle.textContent = 'Your cart is empty.';
  view.innerHTML = emptyState({
    icon: icons.bag,
    title: 'Your cart is empty',
    text: 'Find a physics, maths or computer science book, or something to read just for fun.',
    action: '<a class="btn btn-primary" href="/shop.html">Browse books</a>',
  });
}

function lineHTML(line, problem) {
  const url = `/book.html?id=${line.bookId}`;
  const isPdf = line.format === 'pdf';
  const max = isPdf ? 1 : Math.min(MAX_QTY, Math.max(line.stock, 1));
  // When the print copy has sold out, offer the PDF instead (if there is one and it isn't in the cart).
  const canSwitch = !isPdf && problem && line.hasPdf && !cart.quantityOf(line.bookId, 'pdf');
  return `
    <div class="cart-line" data-id="${line.bookId}" data-format="${line.format}">
      <a class="thumb" href="${url}" tabindex="-1" aria-hidden="true">${coverHTML(line)}</a>
      <div>
        <h3><a href="${url}">${esc(line.title)}</a></h3>
        <div class="by">${esc(shortAuthors(line.authors))}${line.edition ? ` · ${esc(line.edition)}` : ''}</div>
        <div class="unit">${formatBadge(line.format)}<span>${money(line.priceCents)}${isPdf ? ' · single-user licence' : ' each'}</span></div>
        ${problem ? `<div class="problem">${esc(problem.message)}</div>` : ''}
        <div class="controls">
          ${isPdf ? '' : `
          <div class="qty sm" role="group" aria-label="Quantity for ${esc(line.title)}">
            <button type="button" data-qty="${line.quantity - 1}" aria-label="Decrease quantity">${icons.minus}</button>
            <input type="number" value="${line.quantity}" min="1" max="${max}" data-qty-input aria-label="Quantity">
            <button type="button" data-qty="${line.quantity + 1}" aria-label="Increase quantity" ${line.quantity >= max ? 'disabled' : ''}>${icons.plus}</button>
          </div>`}
          ${canSwitch ? '<button class="switch-format" type="button" data-switch>Get the PDF instead</button>' : ''}
          <button class="remove" type="button" data-remove>${icons.trash} Remove</button>
        </div>
      </div>
      <div class="line-total">${money(line.lineTotalCents)}</div>
    </div>`;
}

function render(quote) {
  const count = quote.lines.reduce((n, l) => n + l.quantity, 0);
  subtitle.textContent = `You have ${count} item${count === 1 ? '' : 's'} in your cart.`;
  const problems = Object.fromEntries(quote.problems.map((p) => [p.key, p]));
  const blocked = quote.problems.length > 0;

  view.innerHTML = `
    <div class="cart-layout">
      <div class="cart-items">${quote.lines.map((l) => lineHTML(l, problems[l.key])).join('')}</div>
      <aside class="summary">
        <h2>Order summary</h2>
        ${shippingProgressHTML(quote)}
        ${totalsHTML(quote)}
        <form class="coupon-form" id="coupon-form">
          <label class="sr-only" for="coupon">Coupon code</label>
          <input class="input" id="coupon" name="coupon" placeholder="Coupon code" value="${esc(quote.coupon || '')}" autocomplete="off">
          <button class="btn btn-secondary" type="submit">${quote.coupon ? 'Remove' : 'Apply'}</button>
        </form>
        <div class="coupon-msg ${couponMessage ? (couponMessage.ok ? 'ok' : 'err') : ''}">${esc(couponMessage?.text || 'WELCOME10 takes 10% off. SEMESTER20 takes 20% off orders over PKR 3,000.')}</div>
        <a class="btn btn-primary btn-lg btn-block ${blocked ? 'disabled' : ''}" href="/checkout.html" id="checkout-btn" ${blocked ? 'aria-disabled="true"' : ''}>
          Checkout ${icons.arrow}
        </a>
        ${blocked ? '<p class="coupon-msg err" style="margin-top:10px">Please fix the items marked above to continue.</p>' : ''}
        <div class="secure-note">${icons.lock} Secure checkout</div>
        <a class="btn btn-ghost btn-block" href="/shop.html" style="margin-top:8px">Continue shopping</a>
      </aside>
    </div>`;
}

async function refresh() {
  const items = cart.items();
  if (!items.length) return renderEmpty();
  try {
    const quote = await api('/cart/quote', { method: 'POST', body: { items, coupon: cart.coupon } });

    // Drop books (or PDF editions) that are no longer sold.
    const gone = quote.problems.filter((p) => p.removable);
    if (gone.length) {
      gone.forEach((p) => cart.remove(p.bookId, p.format));
      toast('Some items were removed because they are no longer available.', { type: 'error' });
      return; // removing items fires cart:change, which refreshes again
    }
    if (quote.couponError) {
      couponMessage = { ok: false, text: quote.couponError };
      cart.coupon = '';
    }
    render(quote);
  } catch (err) {
    view.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load your cart', text: err.message });
  }
}

/* ---------- Events (delegated, since the view re-renders) ---------- */
view.addEventListener('click', (e) => {
  const line = e.target.closest('.cart-line');
  const id = Number(line?.dataset.id);
  const format = line?.dataset.format;
  const qtyBtn = e.target.closest('[data-qty]');
  if (line && qtyBtn) {
    cart.set(id, format, Number(qtyBtn.dataset.qty));
  } else if (line && e.target.closest('[data-switch]')) {
    cart.remove(id, 'print');
    cart.add(id, 'pdf', 1);
    toast('Switched to the PDF edition.', { type: 'success' });
  } else if (line && e.target.closest('[data-remove]')) {
    cart.remove(id, format);
    toast('Removed from your cart.');
  } else if (e.target.closest('#checkout-btn[aria-disabled="true"]')) {
    e.preventDefault();
  }
});

view.addEventListener('change', (e) => {
  if (!e.target.matches('[data-qty-input]')) return;
  const line = e.target.closest('.cart-line');
  const value = Math.floor(Number(e.target.value));
  cart.set(Number(line.dataset.id), line.dataset.format,
    Number.isFinite(value) && value > 0 ? Math.min(value, Number(e.target.max)) : 1);
});

view.addEventListener('submit', async (e) => {
  if (e.target.id !== 'coupon-form') return;
  e.preventDefault();
  const button = e.target.querySelector('button');
  if (cart.coupon) {
    cart.coupon = '';
    couponMessage = { ok: true, text: 'Coupon removed.' };
    return refresh();
  }
  const code = e.target.elements.namedItem('coupon').value.trim().toUpperCase();
  if (!code) return;
  setLoading(button, true);
  try {
    const quote = await api('/cart/quote', { method: 'POST', body: { items: cart.items(), coupon: code } });
    if (quote.couponError) {
      couponMessage = { ok: false, text: quote.couponError };
    } else {
      cart.coupon = code;
      couponMessage = { ok: true, text: `${code} applied — you save ${money(quote.discountCents)}.` };
    }
    render(quote.couponError ? { ...quote, coupon: null } : quote);
  } catch (err) {
    toast(err.message, { type: 'error' });
    setLoading(button, false);
  }
});

window.addEventListener('cart:change', refresh);
refresh();
