"""Template tags that load the GTM container and push the shop's GA4 events to the dataLayer.

Every tag renders nothing while no container ID is entered in the shop management (Shop → Google Tag Manager).
"""

from django import template
from django.template.loader import render_to_string
from django.utils.safestring import mark_safe

from lfs_gtm.ga4_events import (
    build_ga4_add_payment_info,
    build_ga4_add_shipping_info,
    build_ga4_add_to_cart,
    build_ga4_begin_checkout,
    build_ga4_purchase,
    build_ga4_view_item,
    build_ga4_view_item_list,
)
from lfs_gtm.models import get_container_id

register = template.Library()


@register.simple_tag
def gtm_script(gtm_id: str | None = None) -> str:
    """Render the Consent Mode defaults and the GTM loader for ``gtm_id``, else for the shop's container ID."""
    gtm_id = gtm_id or get_container_id()
    return render_to_string("lfs_gtm/gtm_script.html", {"gtm_id": gtm_id})


@register.simple_tag
def gtm_noscript(gtm_id: str | None = None) -> str:
    """Render the GTM ``<noscript>`` iframe for ``gtm_id``, else for the shop's container ID."""
    gtm_id = gtm_id or get_container_id()
    return render_to_string("lfs_gtm/gtm_noscript.html", {"gtm_id": gtm_id})


@register.simple_tag(takes_context=True)
def datalayer_push(context, event=None, element_id="datalayer-event"):
    """Push ``event`` to the dataLayer, as JSON in the element ``element_id``; nothing without a container ID."""
    gtm_id = get_container_id()
    return render_to_string(
        "lfs_gtm/datalayer_event_script.html",
        {
            "event": event,
            "gtm_id": gtm_id,
            "element_id": element_id,
        },
    )


@register.simple_tag(takes_context=True)
def added_to_cart_script(context, snapshot=None):
    event = build_ga4_add_to_cart(snapshot)
    return datalayer_push(context, event=event, element_id="added-to-cart-event")


@register.simple_tag(takes_context=True)
def view_item_script(context, snapshot=None):
    event = build_ga4_view_item(snapshot)
    return datalayer_push(context, event=event, element_id="view-item-event")


@register.simple_tag(takes_context=True)
def view_item_list_script(context, snapshot=None):
    event = build_ga4_view_item_list(snapshot)
    return datalayer_push(context, event=event, element_id="view-item-list-event")


@register.simple_tag(takes_context=True)
def begin_checkout_script(context, snapshot=None):
    event = build_ga4_begin_checkout(snapshot)
    return datalayer_push(context, event=event, element_id="begin-checkout-event")


@register.simple_tag(takes_context=True)
def purchase_script(context, snapshot=None):
    event = build_ga4_purchase(snapshot)
    return datalayer_push(context, event=event, element_id="purchase-event")


@register.simple_tag(takes_context=True)
def shipping_payment_info_script(context, snapshot=None):
    """Push add_shipping_info and add_payment_info; the shop chooses shipping and payment on one page."""
    shipping = datalayer_push(
        context, event=build_ga4_add_shipping_info(snapshot), element_id="add-shipping-info-event"
    )
    payment = datalayer_push(context, event=build_ga4_add_payment_info(snapshot), element_id="add-payment-info-event")
    return mark_safe(shipping + payment)
