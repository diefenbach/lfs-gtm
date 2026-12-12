# lfs-gtm

Google Tag Manager for [LFS](https://github.com/diefenbach/django-lfs) shops: loads the GTM container with Google
Consent Mode v2, applies the visitor's choice from LFS's cookie banner, and pushes the GA4 e-commerce events of the shop (`view_item_list`, `view_item`, `add_to_cart`, `begin_checkout`,
`purchase`) to the `dataLayer`.

What it does not do: the cookie banner (that is part of LFS since 1.18, `lfs.cookie_consent`) and the configuration inside Google Tag Manager
(triggers, GA4 tags), which you set up in your GTM container (see [Set up the GTM container](#set-up-the-gtm-container)).

## Installation

```sh
pip install lfs-gtm
```

Add the app and run the migrations:

```python
INSTALLED_APPS = [
    # ...
    "lfs_gtm",
]
```

```sh
python manage.py migrate lfs_gtm
```

Then enter your container ID (`GTM-XXXXXXX`) in the shop management under **Shop → Google Tag Manager** and save.
Until a container ID is entered none of the tags renders anything; emptying the field switches GTM off again.

lfs-gtm declares on its app configuration that Google Tag Manager needs consent for analytics
(`lfs_consent`), so LFS shows its cookie banner and lists Google Tag Manager in the settings dialog. Without consent
GTM gets no analytics or ad storage.

With LFS's default theme that is all: the theme includes the banner and every tag below when `lfs_gtm` is installed.
With your own theme, add the tags as described in [Templates](#templates).

## Upgrading to 1.4.0 (django-lfs 1.18)

lfs-gtm 1.4.0 needs django-lfs 1.18.1, which shows the cookie consent banner itself. Remove `lfs_cookie_consent` from
`INSTALLED_APPS` and lfs-cookie-consent from your requirements (django-lfs 1.18 refuses to start while it is installed,
check `lfs.cookie_consent.E002`), and remove the banner lines from templates based on the default theme; the default
theme includes the banner itself.

## Upgrading from 1.x

`GTM_ID` is no longer read. The migration `lfs_gtm.0002_copy_gtm_id_setting` copies it once into the default shop,
so a live shop keeps tracking; check the ID in Shop → Google Tag Manager, then remove `GTM_ID` from your settings.
lfs-gtm now needs django-lfs 1.14 (Python 3.12, Django 5.2).

## How it works

LFS builds tracker-neutral snapshots of what the visitor sees or buys (no GA4 field names), for example
`lfs.cart.utils.cart_items_to_tracking_snapshot` and `lfs.order.utils.order_to_tracking_snapshot`, and hands them
to the templates. lfs-gtm turns a snapshot into a GA4 event (`lfs_gtm/ga4_events.py`) and renders a small script that
pushes it to the `dataLayer`. GTM then fires the GA4 tags you configured for these event names.

```
LFS view → snapshot in the template context → lfs-gtm tag → dataLayer.push → GTM trigger → GA4 tag
```

lfs-gtm reads the container ID from the shop (model `GtmSettings`, cached until the tab saves it again); the shop's
views and templates hand it the snapshots. Empty snapshots render nothing.

## Consent Mode

`{% gtm_script %}` (or `{% gtm_script "GTM-XXXXXXX" %}` for another container than the shop's) defines `dataLayer` and `gtag()`, sets the Consent Mode defaults (`analytics_storage`,
`ad_storage`, `ad_user_data` and `ad_personalization` `denied`, `wait_for_update: 500`) and loads the container.

`lfs_gtm/lfs_gtm_consent.js` listens to the browser event `lfs:consent-changed` that LFS's cookie banner fires when a
visitor saves a choice, and on every page load once a choice is stored. It then

- calls `gtag('consent', 'update', {analytics_storage, ad_storage, ad_user_data, ad_personalization})`; the three
  ad signals follow the advertising choice,
- pushes `analytics_consent_granted` / `analytics_consent_denied` and `advertising_consent_granted` /
  `advertising_consent_denied` to the `dataLayer`,
- deletes the Google Analytics or Ads cookies of a category the visitor declined.

The event's `detail` carries `necessary`, `analytics` and `advertising` (booleans) and an optional `timestamp`.

## Templates

LFS's default theme does this for you. In your own theme, the order in the base template matters: the consent
adapter must listen before LFS's banner script fires its first `lfs:consent-changed`. The banner's tags come with LFS
(see "Cookie consent" in the LFS developer documentation):

```django
{% load static lfs_cookie_consent_tags lfs_gtm_tags %}
{% cookie_consent_needed as consent_needed %}
<head>
    {% gtm_script %}
    {% if consent_needed %}<link rel="stylesheet" href="{% static 'lfs_cookie_consent/lfs_cookie_consent.css' %}">{% endif %}
</head>
<body>
    {% gtm_noscript %}
    {% cookie_banner %}
    {% cookie_modal %}
    ...
    {% if consent_needed %}<script defer src="{% static 'lfs_cookie_consent/lfs_cookie_consent.js' %}"></script>{% endif %}
    <script defer src="{% static 'lfs_gtm/lfs_gtm_consent.js' %}"></script>
</body>
```

The e-commerce events, each in the template LFS renders for that page:

| Template | Tag | GA4 event | Fires |
|---|---|---|---|
| `lfs/catalog/category_base.html` | `{% view_item_list_script item_list_tracking %}` | `view_item_list` | on a category page with products, per page of the list |
| `lfs/search/search_results.html` | `{% view_item_list_script item_list_tracking %}` | `view_item_list` | on search results with a search term |
| `lfs/catalog/product_base.html` | `{% view_item_script product_tracking %}` | `view_item` | when the product page loads, for the variant shown |
| `lfs/cart/cart.html` | `{% added_to_cart_script added_to_cart_tracking %}` | `add_to_cart` | once after a product was added to the cart |
| `lfs/checkout/new_addresses.html` | `{% begin_checkout_script begin_checkout_tracking %}` | `begin_checkout` | once when the checkout starts (GET of the address step) |
| `lfs/checkout/new_check_and_pay.html` | `{% shipping_payment_info_script shipping_payment_tracking %}` | `add_shipping_info`, `add_payment_info` | once on check-and-pay after the shipping and payment step was sent (needs LFS 1.4) |
| `lfs/checkout/thank_you_page.html` | `{% purchase_script order_tracking %}` | `purchase` | once on the thank-you page after an order |

`add_to_cart`, `begin_checkout`, `add_shipping_info`, `add_payment_info` and `purchase` fire once per action: LFS stores the snapshot in the session where the
action happens (adding to the cart, "Checkout", placing the order) and takes it out on the page that shows the
result, so reloading that page does not count the action again. `view_item` and `view_item_list` fire on every page
load.

Not covered: `page_view` (comes from the GA4 configuration in GTM), `view_cart`, and a new `view_item` when the
visitor switches the variant on the product page without reloading it.

`{% datalayer_push event "element-id" %}` pushes any event dict you build yourself.

## Events

The GA4 events follow Google's recommended e-commerce events:

| Event | `ecommerce` fields |
|---|---|
| `view_item_list` | `item_list_id`, `item_list_name`, `currency`, `value`, `items` |
| `view_item`, `add_to_cart`, `begin_checkout` | `currency`, `value`, `items` |
| `add_shipping_info` | `currency`, `value`, `shipping_tier` (name of the shipping method), `items` |
| `add_payment_info` | `currency`, `value`, `payment_type` (name of the payment method), `items` |
| `purchase` | `transaction_id`, `currency`, `value`, `tax`, `shipping`, `items` |

Each item has `item_id` (the SKU), `item_name`, `price` and `quantity`, and `item_category` (the name of the
product's first category) when the shop knows it (LFS 1.3 and later). For a category list `item_list_id` is the
category's slug and `item_list_name` its name; for search results they are `search` and the search term.

## Set up the GTM container

In Google Tag Manager, for each event name above:

1. A trigger of type *Custom Event* with exactly that event name.
2. A GA4 event tag that sends the `ecommerce` data of the push (`items`, `value`, `currency`, `transaction_id`, …).
3. Consent: let the tags respect Consent Mode; the `*_consent_*` events can serve as additional triggers.

Checklist: container ID entered in Shop → Google Tag Manager · base template in the order above · a trigger and GA4 tag per event · consent settings in
GTM match the categories of the banner.

## Adding an event

1. In LFS (or your shop): build a tracker-neutral snapshot and put it into the template context, through the session
   if it should fire once per action.
2. In `lfs_gtm/ga4_events.py`: a `build_ga4_<event>(snapshot)` that returns the GA4 payload, or `None`.
3. In `lfs_gtm/templatetags/lfs_gtm_tags.py`: a tag that calls it and renders `lfs_gtm/datalayer_event_script.html`.
4. In the template: load `lfs_gtm_tags` and use the tag.

## Development

```sh
uv sync --group test
uv run pytest
uvx ruff check . && uvx ruff format --check .
```

The tests of the snapshots and of where the events fire are in django-lfs (`lfs/catalog/tests/test_product_tracking.py`,
`lfs/catalog/tests/test_item_list_tracking.py`, `lfs/checkout/tests/test_begin_checkout_gtm.py`).

## License

MIT, see [LICENSE](LICENSE).
