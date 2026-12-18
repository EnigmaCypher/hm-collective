import { api } from '../api.js';
import { cart } from '../cart.js';
import {
  initLayout, requireUser, icons, esc, money, emptyState, setLoading, showFormError, coverHTML, shortAuthors,
} from '../ui.js';
import { totalsHTML } from '../summary.js';

initLayout();

const view = document.getElementById('checkout-view');
const form = document.getElementById('checkout-form');
const errorBox = document.getElementById('checkout-error');
const placeBtn = document.getElementById('place-order');
const shippingFields = document.getElementById('shipping-fields');
document.getElementById('lock-icon').outerHTML = icons.lock;
document.getElementById('digital-icon').outerHTML = icons.download;

const field = (name) => form.elements.namedItem(name);
let current = null; // the latest quote

function renderSummary(quote) {
  document.getElementById('mini-lines').innerHTML = quote.lines
    .map((l) => `
      <div class="mini-line">
        <div class="thumb">${coverHTML(l)}</div>
        <div>
          <div class="t">${esc(l.title)}</div>
          <div class="q">${esc(shortAuthors(l.authors))} · ${l.format === 'pdf' ? 'PDF' : `Print × ${l.quantity}`}</div>
        </div>
        <strong>${money(l.lineTotalCents)}</strong>
      </div>`)
    .join('');
  document.getElementById('totals').innerHTML = totalsHTML(quote);
}

/** Show only the steps this order needs: an address for print books, a note for PDFs. */
function configure(quote, user) {
  const shippingPanel = document.getElementById('shipping-panel');
  const digitalPanel = document.getElementById('digital-panel');
  shippingPanel.hidden = !quote.hasPrint;
  // A disabled fieldset's inputs are skipped by validation and FormData.
  shippingFields.disabled = !quote.hasPrint;
  digitalPanel.hidden = !quote.hasDigital;
  document.getElementById('digital-step').textContent = quote.hasPrint ? '2' : '1';
  document.getElementById('payment-step').textContent = String(1 + Number(quote.hasPrint) + Number(quote.hasDigital));
  document.getElementById('digital-text').textContent = quote.hasPrint
    ? `Your PDFs are ready in My library as soon as you place the order, while the print books are on their way. Signed in as ${user.email}.`
    : `As soon as you place the order you can download them from My library, on any device you sign in on. Signed in as ${user.email}.`;

  const cod = form.querySelector('input[value="cod"]');
  const online = form.querySelector('input[value="online"]');
  cod.disabled = quote.hasDigital;
  document.getElementById('cod-text').textContent = quote.hasDigital
    ? 'Not available for PDF editions, which are delivered straight away.'
    : 'Pay in cash when your books arrive.';
  if (quote.hasDigital) online.checked = true;
  else if (!form.querySelector('input[name="paymentMethod"]:checked')) cod.checked = true;
}

// Pre-fill the form with the address from the customer's most recent print order.
async function fillLastAddress(user) {
  if (!field('fullName').value) field('fullName').value = user.name;
  try {
    const { orders } = await api('/orders');
    const last = orders.find((o) => o.shipping)?.shipping;
    if (!last) return;
    for (const [name, value] of Object.entries(last)) {
      const input = field(name);
      if (input && !input.dataset.touched) input.value = value;
    }
  } catch { /* not critical */ }
}

form.addEventListener('input', (e) => { e.target.dataset.touched = '1'; });

async function init() {
  const user = await requireUser();
  if (!user) return;

  const items = cart.items();
  if (!items.length) {
    view.innerHTML = emptyState({
      icon: icons.bag,
      title: 'Your cart is empty',
      text: 'Add some books to your cart before checking out.',
      action: '<a class="btn btn-primary" href="/shop.html">Browse books</a>',
    });
    return;
  }

  try {
    const quote = await api('/cart/quote', { method: 'POST', body: { items, coupon: cart.coupon } });
    if (quote.problems.length) {
      location.replace('/cart.html');
      return;
    }
    current = quote;
    renderSummary(quote);
    configure(quote, user);
    form.hidden = false;
    if (quote.hasPrint) fillLastAddress(user);
  } catch (err) {
    view.innerHTML = emptyState({ icon: icons.alert, title: 'Could not load checkout', text: err.message });
  }
}

form.addEventListener('submit', async (e) => {
  e.preventDefault();
  showFormError(errorBox, '');

  // Use the browser's built-in validation for the shipping fields (skipped when they're disabled).
  const firstInvalid = [...form.elements].find((el) => el.willValidate && !el.checkValidity());
  if (firstInvalid) {
    firstInvalid.focus();
    showFormError(errorBox, firstInvalid.validity.tooShort
      ? `${firstInvalid.labels?.[0]?.textContent || 'This field'} looks too short.`
      : 'Please fill in all the shipping details.');
    return;
  }

  const data = Object.fromEntries(new FormData(form));
  const body = { items: cart.items(), coupon: cart.coupon, paymentMethod: data.paymentMethod };
  if (current?.hasPrint) {
    body.shipping = Object.fromEntries(
      ['fullName', 'address', 'city', 'postalCode', 'country', 'phone'].map((k) => [k, String(data[k] || '').trim()]),
    );
  }

  setLoading(placeBtn, true);
  try {
    const { order } = await api('/orders', { method: 'POST', body });
    cart.clear();
    location.replace(`/order.html?id=${order.id}&placed=1`);
  } catch (err) {
    showFormError(errorBox, err.message);
    setLoading(placeBtn, false);
    if (err.status === 401) location.replace(`/login.html?next=${encodeURIComponent('/checkout.html')}`);
    if (err.status === 409) setTimeout(() => location.replace('/cart.html'), 2500);
  }
});

init();
