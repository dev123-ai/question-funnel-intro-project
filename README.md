# Question Funnel – intro project

A WordPress landing page (top of the page only) that sends visitors to a Shopify checkout or a HubSpot opt-in. GA4 follows each visitor from the button click through to the purchase or the completed sign-up, and a one-page dashboard shows the results.

| Piece | Where it lives |
|---|---|
| Landing page (Elementor) | https://intro-project.devhubstagings.com/ |
| Shopify dev store | Free development store, product "The Question Funnel (Hardcover + eBook)" and the add-on upsell "Survey Templates Pack (Digital Add-on)". The store password is in the handover note. |
| CRM | HubSpot free CRM, which receives the "Free chapter" sign-ups as new contacts |
| Analytics | GA4 property 568963918 (`G-C1BM5DK5QD`), loaded through GTM container `GTM-WCG43P45` on the landing page and through a Shopify Custom Pixel on the store |
| Dashboard (one page) | https://devhub-project.github.io/question-funnel-intro-project/ (built from `docs/`) |
| Extra: Looker Studio report | https://lookerstudio.google.com/reporting/24263b2f-1d6a-494d-a03c-a9dfe414e0a2 (the Overview page is the one-page summary; the other pages break it down) |

Most of the build uses ready-made tools: Elementor, Shopify, HubSpot, GTM, GA4 and Looker Studio. Custom code was needed in only four places:

- passing the GA4 visitor id from the landing page to Shopify, so the purchase joins up with the click
- sending the Elementor form to HubSpot
- tracking the Shopify checkout
- the small live dashboard

## Files

```
wordpress/
  hubspot-elementor-signup.php      Code Snippet that sends each Elementor sign-up (first name, email,
                                    GA client id) to HubSpot through the HubSpot Forms API
  elementor/
    landing-page.json               Elementor export of the landing page (headline, product, Buy + Sign Up buttons)
    sign-up-popup.json              Elementor export of the sign-up pop-up form (first name + email)
gtm/
  gtm-container-GTM-WCG43P45.json   GTM container, importable via Admin > Import container
  build_container.py                Script that writes the container JSON above
  elementor-form-listener.html      Custom HTML tag: pushes `signup_submit` when the Elementor form
                                    actually submits successfully, and stores the GA client id in a hidden field
  buy-link-decorator.html           Custom HTML tag: adds the GA4 client/session ids to the Buy link,
                                    so the Shopify purchase belongs to the same GA4 visitor
shopify/
  custom-pixel.js                   Shopify Customer events > Custom pixel: sends begin_checkout and
                                    purchase (value, currency, items, transaction id) to the same GA4 property
docs/
  index.html                        One-page dashboard (GitHub Pages): Buy clicks, Sign Up clicks,
                                    sign-ups, purchases, revenue and the two funnels
  data.json                         Fallback numbers for the dashboard if the live feed is unavailable
apps-script/
  Code.gs, appsscript.json          Google Apps Script web app that reads GA4 (Data API) and returns the
                                    dashboard totals as JSON, so the dashboard is live with no keys in the repo
looker-design/
  build.py, assets.py               Generate the design mockup and the background/sidebar images used
                                    in the Looker Studio report
  assets/                           The generated images (uploaded into Looker Studio as image components)
screenshots/
  shopify-test-order-1002.jpg       Test order placed with Shopify's test payment gateway
  hubspot-signup-contact.jpg        Test sign-up arriving in HubSpot as a new contact
  ga4-events-all.jpg                GA4 Events report: buy_click, signup_click, generate_lead, begin_checkout, purchase
  ga4-realtime-purchase.jpg         The test purchase arriving in GA4 Realtime
  looker-*.jpg                      The Looker Studio report pages
  looker-redesign-mockup.png        Approved design mockup for the report
```

## GA4 events

| Event | Fired by | When |
|---|---|---|
| `buy_click` | GTM click trigger on `#buy-btn` | Visitor clicks Buy on the landing page |
| `signup_click` | GTM click trigger on `#signup-btn` | Visitor clicks Sign Up (opens the pop-up) |
| `generate_lead` | GTM custom event `signup_submit` | The form was actually submitted successfully, not just clicked |
| `begin_checkout` | Shopify custom pixel | Checkout opened for the product |
| `purchase` | Shopify custom pixel | Order completed (with value and items, including the upsell) |

## How it was tested

- **Purchase:** clicked Buy, completed checkout with Shopify's test gateway and added the upsell. The order appears in Shopify Orders (#1002), and `purchase` ($28.00) appears in GA4.
- **Sign-up:** submitted the pop-up with a first name and email. The contact appears in HubSpot, and `generate_lead` appears in GA4.
- **Events:** every event was checked in GA4 Realtime and in the Events report (see `screenshots/`).
