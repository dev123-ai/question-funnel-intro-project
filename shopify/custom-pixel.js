// Question Funnel - GA4 checkout + purchase tracking
// Shopify admin > Settings > Customer events > Custom pixel ("GA4 - Question Funnel")
//
// Why a custom pixel: it's Shopify's built-in, supported way to run tracking on checkout
// (no app, no theme edits).
//
// How the visitor is followed from the landing page to the purchase:
//   1. On the WordPress landing page, the Buy link carries the visitor's GA4 client_id and
//      session_id as Shopify cart attributes (ga_client_id / ga_session_id) - see gtm/buy-link-decorator.html.
//   2. Shopify keeps those attributes on the cart -> checkout -> order.
//   3. This pixel reads them and sends begin_checkout / purchase to GA4 with the SAME client_id
//      and session_id, so GA4 records Buy click -> checkout -> purchase as one user and one session.
//
// Why hits are sent directly (GA4 /g/collect) instead of loading gtag.js:
//   Custom pixels run in a sandboxed iframe with no cookie access. In testing, gtag.js inside that
//   sandbox started a new GA4 user (extra first_visit + page_view) instead of reusing the
//   client_id it was given. Sending the hit ourselves makes the user + session IDs exact.

const MEASUREMENT_ID = 'G-C1BM5DK5QD';
const ENDPOINT = 'https://www.google-analytics.com/g/collect';

function attr(checkout, key) {
  const list = (checkout && checkout.attributes) || [];
  const hit = list.find((a) => a && a.key === key);
  return hit && hit.value ? String(hit.value) : '';
}

function money(m) {
  return m && typeof m.amount === 'number' ? m.amount : Number((m && m.amount) || 0);
}

function clean(v) {
  return String(v == null ? '' : v).replace(/~/g, '-');
}

// GA4 item format: pr1=id<ID>~nm<NAME>~va<VARIANT>~pr<PRICE>~qt<QTY>
function itemParams(checkout) {
  const params = {};
  ((checkout && checkout.lineItems) || []).forEach((li, i) => {
    const v = li.variant || {};
    const p = v.product || {};
    const parts = [
      'id' + clean(v.sku || p.id || v.id || li.id),
      'nm' + clean(li.title || p.title || ''),
    ];
    if (v.title && v.title !== 'Default Title') parts.push('va' + clean(v.title));
    parts.push('pr' + money(v.price));
    parts.push('qt' + (li.quantity || 1));
    params['pr' + (i + 1)] = parts.join('~');
  });
  return params;
}

// Visitors who did not come from the landing page still get a stable ID for this checkout.
let fallbackClientId = '';
function clientIdFor(checkout) {
  const cid = attr(checkout, 'ga_client_id');
  if (cid) return { cid, fromLanding: true };
  if (!fallbackClientId) {
    fallbackClientId = Math.floor(Math.random() * 2147483647) + '.' + Math.floor(Date.now() / 1000);
  }
  return { cid: fallbackClientId, fromLanding: false };
}

function send(eventName, event, extraParams) {
  const checkout = event.data.checkout;
  const ctx = (event.context && event.context.document) || {};
  const loc = ctx.location || {};
  const ids = clientIdFor(checkout);
  const sid = attr(checkout, 'ga_session_id') || String(Math.floor(Date.now() / 1000));

  const q = Object.assign({
    v: '2',
    tid: MEASUREMENT_ID,
    cid: ids.cid,
    sid: sid,
    sct: '1',
    seg: '1',
    _p: String(Math.floor(Math.random() * 1e9)),
    en: eventName,
    dl: loc.href || '',
    dt: ctx.title || '',
    dr: ctx.referrer || '',
    cu: (checkout.totalPrice && checkout.totalPrice.currencyCode) || checkout.currencyCode || 'USD',
    'epn.value': String(money(checkout.totalPrice)),
    'ep.landing_page_visitor': ids.fromLanding ? 'yes' : 'no',
  }, itemParams(checkout), extraParams || {});

  // A checkout visitor who never touched the landing page is a new GA4 user + session.
  if (!ids.fromLanding) { q._fv = '1'; q._ss = '1'; }

  const url = ENDPOINT + '?' + Object.keys(q)
    .filter((k) => q[k] !== '' && q[k] != null)
    .map((k) => encodeURIComponent(k) + '=' + encodeURIComponent(q[k]))
    .join('&');

  fetch(url, { method: 'POST', mode: 'no-cors', keepalive: true }).catch(() => {});
}

analytics.subscribe('checkout_started', (event) => {
  send('begin_checkout', event);
});

analytics.subscribe('checkout_completed', (event) => {
  const checkout = event.data.checkout;
  send('purchase', event, {
    'ep.transaction_id': String((checkout.order && checkout.order.id) || checkout.token || ''),
    'epn.tax': String(money(checkout.totalTax)),
    'epn.shipping': String(money(checkout.shippingLine && checkout.shippingLine.price)),
  });
});
