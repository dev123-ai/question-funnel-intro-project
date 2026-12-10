/**
 * Question Funnel - GA4 data feed for the dashboard (Google Apps Script web app).
 *
 * What it does:
 *   Reads the dashboard numbers from GA4 (property 568963918) with the Google Analytics Data API
 *   and returns them as JSON. The GitHub Pages dashboard (docs/index.html) fetches this URL on
 *   every visit, so the numbers stay current with no keys, secrets or scheduled jobs.
 *
 * Why Apps Script: it runs as the Google account that already owns the GA4 property, so there is
 * no service account or API key to manage, and it is free. Only aggregated totals are returned.
 *
 * Setup (once):
 *   1. script.google.com > New project > paste this file.
 *   2. Services (+) > "Google Analytics Data API" > Add (identifier: AnalyticsData).
 *   3. Deploy > New deployment > Web app: Execute as "Me", Who has access "Anyone" > Deploy > Authorise.
 *   4. Put the web app URL in FEED_URL in docs/index.html.
 */

var PROPERTY_ID  = '568963918';
var START_DATE   = '2026-12-10';                        // day the tracking went live
var LANDING_HOST = 'intro-project.devhubstagings.com';
var UPSELL_ITEM  = 'Survey Templates Pack';
var CURRENCY     = 'USD';
var CACHE_SECONDS = 600;                                // GA4 quota-friendly: refresh at most every 10 min

var EVENTS = {
  buy_click: 'buy_clicks',
  signup_click: 'signup_clicks',
  generate_lead: 'signups',
  begin_checkout: 'checkouts',
  purchase: 'purchases'
};
var KEYS = ['landing_visitors', 'buy_clicks', 'signup_clicks', 'signups', 'checkouts', 'purchases', 'revenue', 'upsell_orders'];

function doGet() {
  var cache = CacheService.getScriptCache();
  var json = cache.get('dashboard');
  if (!json) {
    json = JSON.stringify(buildData_());
    cache.put('dashboard', json, CACHE_SECONDS);
  }
  return ContentService.createTextOutput(json).setMimeType(ContentService.MimeType.JSON);
}

/** Run this from the editor to check the numbers (View > Logs). */
function testFeed() {
  Logger.log(JSON.stringify(buildData_(), null, 2));
}

function buildData_() {
  var daily = {};
  function day(yyyymmdd) {
    var iso = yyyymmdd.slice(0, 4) + '-' + yyyymmdd.slice(4, 6) + '-' + yyyymmdd.slice(6, 8);
    if (!daily[iso]) {
      daily[iso] = { date: iso };
      KEYS.forEach(function (k) { daily[iso][k] = 0; });
    }
    return daily[iso];
  }

  // 1) Event counts per day.
  report_(['date', 'eventName'], ['eventCount'], {
    filter: { fieldName: 'eventName', inListFilter: { values: Object.keys(EVENTS) } }
  }).forEach(function (r) { day(r.d[0])[EVENTS[r.d[1]]] += Number(r.m[0]); });

  // 2) Visitors to the landing page.
  report_(['date'], ['totalUsers'], {
    filter: { fieldName: 'hostName', stringFilter: { value: LANDING_HOST } }
  }).forEach(function (r) { day(r.d[0]).landing_visitors += Number(r.m[0]); });

  // 3) Revenue.
  report_(['date'], ['purchaseRevenue'], null)
    .forEach(function (r) { day(r.d[0]).revenue += Math.round(Number(r.m[0]) * 100) / 100; });

  // 4) Upsell: add-on units purchased (one per order in this store).
  report_(['date'], ['itemsPurchased'], {
    filter: { fieldName: 'itemName', stringFilter: { value: UPSELL_ITEM, matchType: 'CONTAINS' } }
  }).forEach(function (r) { day(r.d[0]).upsell_orders += Number(r.m[0]); });

  var rows = Object.keys(daily).sort().map(function (k) { return daily[k]; });
  var totals = {};
  KEYS.forEach(function (k) {
    totals[k] = rows.reduce(function (s, r) { return s + r[k]; }, 0);
  });
  totals.revenue = Math.round(totals.revenue * 100) / 100;

  return {
    sample: false,
    generated_at: new Date().toISOString(),
    date_range: { start: START_DATE, end: Utilities.formatDate(new Date(), 'America/New_York', 'yyyy-MM-dd') },
    source: 'GA4 property ' + PROPERTY_ID + ' (Data API, via Apps Script)',
    currency: CURRENCY,
    totals: totals,
    daily: rows
  };
}

function report_(dims, metrics, dimensionFilter) {
  var req = {
    dateRanges: [{ startDate: START_DATE, endDate: 'today' }],
    dimensions: dims.map(function (n) { return { name: n }; }),
    metrics: metrics.map(function (n) { return { name: n }; }),
    limit: 10000
  };
  if (dimensionFilter) req.dimensionFilter = dimensionFilter;
  var res = AnalyticsData.Properties.runReport(req, 'properties/' + PROPERTY_ID);
  return (res.rows || []).map(function (row) {
    return {
      d: row.dimensionValues.map(function (v) { return v.value; }),
      m: row.metricValues.map(function (v) { return v.value; })
    };
  });
}
