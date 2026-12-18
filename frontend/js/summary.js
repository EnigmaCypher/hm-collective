// Order-summary rows shared by the cart, checkout and order pages.
import { money, esc } from './ui.js';

export function totalsHTML(quote) {
  const shipping = quote.hasPrint === false
    ? '<span class="muted">Not needed</span>'
    : quote.shippingCents ? money(quote.shippingCents) : 'Free';
  return `
    <div class="summary-row"><span>Subtotal</span><span>${money(quote.subtotalCents)}</span></div>
    ${quote.discountCents ? `<div class="summary-row discount"><span>Discount (${esc(quote.coupon)})</span><span>−${money(quote.discountCents)}</span></div>` : ''}
    <div class="summary-row"><span>Shipping</span><span>${shipping}</span></div>
    <div class="summary-row total"><span>Total</span><span>${money(quote.totalCents)}</span></div>`;
}

/** Free-shipping progress, based on the print books in the cart (PDFs never ship). */
export function shippingProgressHTML(quote) {
  if (!quote.hasPrint) {
    return quote.hasDigital
      ? '<div class="ship-progress">Only PDF editions in your cart, so there’s <strong>nothing to ship</strong>. They’ll be in your library as soon as you pay.</div>'
      : '';
  }
  const threshold = quote.freeShippingThresholdCents;
  const spent = quote.printSubtotalCents;
  const pct = Math.min(100, Math.round((spent / threshold) * 100));
  const text = spent >= threshold
    ? 'Your print books ship <strong>free</strong>.'
    : `Add <strong>${money(threshold - spent)}</strong> more in print books for free shipping.`;
  return `<div class="ship-progress">${text}<div class="bar"><span style="width:${pct}%"></span></div></div>`;
}
