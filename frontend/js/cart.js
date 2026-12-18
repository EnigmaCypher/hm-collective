// The shopping cart lives in localStorage as [{ bookId, format, quantity }].
// format is "print" or "pdf". A PDF is a personal licence, so its quantity is always 1.
// Prices are never stored here: the server prices the cart from the database.

const CART_KEY = 'hmc:cart';
const COUPON_KEY = 'hmc:coupon';
export const MAX_QTY = 99;
const FORMATS = ['print', 'pdf'];

function read() {
  try {
    const items = JSON.parse(localStorage.getItem(CART_KEY));
    if (!Array.isArray(items)) return [];
    return items.filter(
      (i) => Number.isInteger(i?.bookId) && FORMATS.includes(i?.format)
        && Number.isInteger(i?.quantity) && i.quantity > 0,
    );
  } catch {
    return [];
  }
}

function write(items) {
  localStorage.setItem(CART_KEY, JSON.stringify(items));
  window.dispatchEvent(new CustomEvent('cart:change'));
}

const clamp = (format, n) => (format === 'pdf' ? 1 : Math.max(1, Math.min(MAX_QTY, Math.floor(n))));
const find = (items, bookId, format) => items.find((i) => i.bookId === bookId && i.format === format);

export const cart = {
  items: read,

  count() {
    return read().reduce((sum, i) => sum + i.quantity, 0);
  },

  quantityOf(bookId, format) {
    return find(read(), bookId, format)?.quantity ?? 0;
  },

  add(bookId, format, quantity = 1) {
    const items = read();
    const line = find(items, bookId, format);
    if (line) line.quantity = clamp(format, line.quantity + quantity);
    else items.push({ bookId, format, quantity: clamp(format, quantity) });
    write(items);
  },

  set(bookId, format, quantity) {
    if (quantity <= 0) return this.remove(bookId, format);
    const items = read();
    const line = find(items, bookId, format);
    if (!line) return;
    line.quantity = clamp(format, quantity);
    write(items);
  },

  remove(bookId, format) {
    write(read().filter((i) => !(i.bookId === bookId && i.format === format)));
  },

  clear() {
    write([]);
    this.coupon = '';
  },

  get coupon() {
    return localStorage.getItem(COUPON_KEY) || '';
  },

  set coupon(code) {
    if (code) localStorage.setItem(COUPON_KEY, code.toUpperCase());
    else localStorage.removeItem(COUPON_KEY);
  },
};

// Keep the cart badge in sync when the cart changes in another tab.
window.addEventListener('storage', (e) => {
  if (e.key === CART_KEY) window.dispatchEvent(new CustomEvent('cart:change'));
});
