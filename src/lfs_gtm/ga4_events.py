"""Map tracker-neutral shop snapshots to GA4 dataLayer event payloads."""

from __future__ import annotations

from typing import TypedDict


class _SnapshotLine(TypedDict, total=False):
    """One line of an LFS tracking snapshot; ``category`` is missing in snapshots of LFS 1.2 and older."""

    sku: str
    name: str
    category: str | None
    price: float
    quantity: float


class _GA4Item(TypedDict, total=False):
    """One entry of the ``items`` list of a GA4 ecommerce event."""

    item_id: str
    item_name: str
    item_category: str
    price: float
    quantity: float


def _ga4_item(line: _SnapshotLine) -> _GA4Item:
    """Map one snapshot line to a GA4 item; the category only when the shop knows it (LFS 1.2 sends none)."""
    item: _GA4Item = {
        "item_id": line["sku"],
        "item_name": line["name"],
        "price": line["price"],
        "quantity": line["quantity"],
    }
    if line.get("category"):
        item["item_category"] = line["category"]
    return item


def build_ga4_add_to_cart(snapshot):
    """
    Convert a cart tracking snapshot from LFS into a GA4 add_to_cart event dict.
    """
    if not snapshot or not snapshot.get("line_items"):
        return None

    items = [_ga4_item(line) for line in snapshot.get("line_items", [])]

    return {
        "event": "add_to_cart",
        "ecommerce": {
            "currency": snapshot.get("currency", "EUR"),
            "value": snapshot["value"],
            "items": items,
        },
    }


def build_ga4_view_item(snapshot):
    """
    Convert a product tracking snapshot from LFS into a GA4 view_item event dict.
    """
    if not snapshot or not snapshot.get("line_items"):
        return None

    items = [_ga4_item(line) for line in snapshot.get("line_items", [])]

    return {
        "event": "view_item",
        "ecommerce": {
            "currency": snapshot.get("currency", "EUR"),
            "value": snapshot["value"],
            "items": items,
        },
    }


def build_ga4_view_item_list(snapshot):
    """
    Convert an item list tracking snapshot from LFS into a GA4 view_item_list event dict.
    """
    if not snapshot or not snapshot.get("line_items"):
        return None

    items = [_ga4_item(line) for line in snapshot.get("line_items", [])]

    return {
        "event": "view_item_list",
        "ecommerce": {
            "item_list_id": snapshot["list_id"],
            "item_list_name": snapshot["list_name"],
            "currency": snapshot.get("currency", "EUR"),
            "value": snapshot["value"],
            "items": items,
        },
    }


def build_ga4_begin_checkout(snapshot):
    """
    Convert a cart tracking snapshot from LFS into a GA4 begin_checkout event dict.
    """
    if not snapshot or not snapshot.get("line_items"):
        return None

    items = [_ga4_item(line) for line in snapshot.get("line_items", [])]

    return {
        "event": "begin_checkout",
        "ecommerce": {
            "currency": snapshot.get("currency", "EUR"),
            "value": snapshot["value"],
            "items": items,
        },
    }


def build_ga4_purchase(snapshot):
    """
    Convert an order tracking snapshot from LFS into a GA4 purchase event dict.
    """
    if not snapshot or not snapshot.get("order_id"):
        return None

    items = [_ga4_item(line) for line in snapshot.get("line_items", [])]

    return {
        "event": "purchase",
        "ecommerce": {
            "transaction_id": snapshot["order_id"],
            "value": snapshot["value"],
            "tax": snapshot["tax"],
            "shipping": snapshot["shipping"],
            "currency": snapshot.get("currency", "EUR"),
            "items": items,
        },
    }


def _checkout_step_event(snapshot, event_name: str, field: str, method_key: str):
    """Build a checkout step event with the cart items and the chosen method under ``field``, if known."""
    if not snapshot or not snapshot.get("line_items"):
        return None
    ecommerce = {
        "currency": snapshot.get("currency", "EUR"),
        "value": snapshot["value"],
        "items": [_ga4_item(line) for line in snapshot["line_items"]],
    }
    if snapshot.get(method_key):
        ecommerce[field] = snapshot[method_key]
    return {"event": event_name, "ecommerce": ecommerce}


def build_ga4_add_shipping_info(snapshot):
    """
    Convert an LFS shipping/payment snapshot into a GA4 add_shipping_info event with the shipping method as
    ``shipping_tier``.
    """
    return _checkout_step_event(snapshot, "add_shipping_info", "shipping_tier", "shipping_method")


def build_ga4_add_payment_info(snapshot):
    """
    Convert an LFS shipping/payment snapshot into a GA4 add_payment_info event with the payment method as
    ``payment_type``.
    """
    return _checkout_step_event(snapshot, "add_payment_info", "payment_type", "payment_method")
