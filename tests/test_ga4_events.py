import pytest

from lfs_gtm.ga4_events import (
    build_ga4_add_payment_info,
    build_ga4_add_shipping_info,
    build_ga4_add_to_cart,
    build_ga4_begin_checkout,
    build_ga4_purchase,
    build_ga4_view_item,
    build_ga4_view_item_list,
)


def test_build_ga4_add_to_cart_maps_snapshot():
    snapshot = {
        "currency": "EUR",
        "value": 22.0,
        "line_items": [
            {"sku": "sku-1", "name": "Product 1", "price": 11.0, "quantity": 2},
        ],
    }
    event = build_ga4_add_to_cart(snapshot)

    assert event["event"] == "add_to_cart"
    assert event["ecommerce"]["currency"] == "EUR"
    assert event["ecommerce"]["value"] == 22.0
    assert len(event["ecommerce"]["items"]) == 1
    assert event["ecommerce"]["items"][0]["item_id"] == "sku-1"
    assert event["ecommerce"]["items"][0]["item_name"] == "Product 1"
    assert event["ecommerce"]["items"][0]["price"] == 11.0
    assert event["ecommerce"]["items"][0]["quantity"] == 2


def test_build_ga4_view_item_list_maps_snapshot():
    snapshot = {
        "list_id": "category-1",
        "list_name": "Category 1",
        "currency": "EUR",
        "value": 30.0,
        "line_items": [
            {"sku": "sku-1", "name": "Product 1", "price": 10.0, "quantity": 1},
            {"sku": "sku-2", "name": "Product 2", "price": 20.0, "quantity": 1},
        ],
    }
    event = build_ga4_view_item_list(snapshot)

    assert event["event"] == "view_item_list"
    assert event["ecommerce"]["item_list_id"] == "category-1"
    assert event["ecommerce"]["item_list_name"] == "Category 1"
    assert event["ecommerce"]["value"] == 30.0
    assert len(event["ecommerce"]["items"]) == 2
    assert event["ecommerce"]["items"][0]["item_id"] == "sku-1"


def test_build_ga4_view_item_list_returns_none_for_empty_snapshot():
    assert build_ga4_view_item_list(None) is None
    assert build_ga4_view_item_list({"list_id": "x", "list_name": "y", "line_items": []}) is None


def test_build_ga4_begin_checkout_maps_snapshot():
    snapshot = {
        "currency": "EUR",
        "value": 22.0,
        "line_items": [
            {"sku": "sku-1", "name": "Product 1", "price": 11.0, "quantity": 2},
        ],
    }
    event = build_ga4_begin_checkout(snapshot)

    assert event["event"] == "begin_checkout"
    assert event["ecommerce"]["currency"] == "EUR"
    assert event["ecommerce"]["value"] == 22.0
    assert len(event["ecommerce"]["items"]) == 1
    assert event["ecommerce"]["items"][0]["item_id"] == "sku-1"


def test_build_ga4_begin_checkout_returns_none_for_empty_snapshot():
    assert build_ga4_begin_checkout(None) is None
    assert build_ga4_begin_checkout({"currency": "EUR", "value": 0, "line_items": []}) is None


def test_build_ga4_add_to_cart_returns_none_for_empty_snapshot():
    assert build_ga4_add_to_cart(None) is None
    assert build_ga4_add_to_cart({"currency": "EUR", "value": 0, "line_items": []}) is None


def test_build_ga4_purchase_maps_snapshot():
    snapshot = {
        "order_id": "ORD-42",
        "currency": "EUR",
        "value": 9.8,
        "tax": 1.56,
        "shipping": 1.0,
        "line_items": [
            {"sku": "sku-1", "name": "Product 1", "price": 1.1, "quantity": 2},
        ],
    }
    event = build_ga4_purchase(snapshot)

    assert event["event"] == "purchase"
    assert event["ecommerce"]["transaction_id"] == "ORD-42"
    assert event["ecommerce"]["value"] == 9.8
    assert event["ecommerce"]["tax"] == 1.56
    assert event["ecommerce"]["shipping"] == 1.0
    assert event["ecommerce"]["currency"] == "EUR"
    assert len(event["ecommerce"]["items"]) == 1
    assert event["ecommerce"]["items"][0]["item_id"] == "sku-1"
    assert event["ecommerce"]["items"][0]["item_name"] == "Product 1"
    assert event["ecommerce"]["items"][0]["price"] == 1.1
    assert event["ecommerce"]["items"][0]["quantity"] == 2


def test_build_ga4_purchase_returns_none_for_empty_snapshot():
    assert build_ga4_purchase(None) is None
    assert build_ga4_purchase({}) is None


def test_build_ga4_view_item_maps_snapshot():
    snapshot = {
        "currency": "EUR",
        "value": 11.0,
        "line_items": [
            {"sku": "sku-1", "name": "Product 1", "price": 11.0, "quantity": 1},
        ],
    }
    event = build_ga4_view_item(snapshot)

    assert event["event"] == "view_item"
    assert event["ecommerce"]["currency"] == "EUR"
    assert event["ecommerce"]["value"] == 11.0
    assert len(event["ecommerce"]["items"]) == 1
    assert event["ecommerce"]["items"][0]["item_id"] == "sku-1"
    assert event["ecommerce"]["items"][0]["item_name"] == "Product 1"
    assert event["ecommerce"]["items"][0]["price"] == 11.0
    assert event["ecommerce"]["items"][0]["quantity"] == 1


def test_build_ga4_view_item_returns_none_for_empty_snapshot():
    assert build_ga4_view_item(None) is None
    assert build_ga4_view_item({"currency": "EUR", "value": 0, "line_items": []}) is None


@pytest.mark.parametrize(
    "build",
    [
        build_ga4_add_to_cart,
        build_ga4_begin_checkout,
        build_ga4_purchase,
        build_ga4_view_item,
        build_ga4_view_item_list,
    ],
)
def test_items_carry_the_category_and_leave_it_out_when_unknown(build):
    """GA4 reports by item category; a product without category (or an older LFS) sends no empty value."""
    snapshot = {
        "order_id": "1",
        "list_id": "x",
        "list_name": "y",
        "value": 30.0,
        "tax": 0,
        "shipping": 0,
        "line_items": [
            {"sku": "sku-1", "name": "Deck board", "category": "Decking", "price": 10.0, "quantity": 1},
            {"sku": "sku-2", "name": "Gift card", "category": None, "price": 10.0, "quantity": 1},
            {"sku": "sku-3", "name": "Old snapshot", "price": 10.0, "quantity": 1},
        ],
    }

    items = build(snapshot)["ecommerce"]["items"]

    assert [item.get("item_category") for item in items] == ["Decking", None, None]
    assert ["item_category" in item for item in items] == [True, False, False]


SHIPPING_PAYMENT = {
    "currency": "EUR",
    "value": 30.0,
    "shipping_method": "Spedition",
    "payment_method": "PayPal",
    "line_items": [{"sku": "sku-1", "name": "Deck board", "category": "Decking", "price": 10.0, "quantity": 3}],
}


def test_add_shipping_info_and_add_payment_info_carry_the_chosen_methods():
    shipping = build_ga4_add_shipping_info(SHIPPING_PAYMENT)
    payment = build_ga4_add_payment_info(SHIPPING_PAYMENT)

    assert shipping["event"] == "add_shipping_info"
    assert shipping["ecommerce"]["shipping_tier"] == "Spedition"
    assert payment["event"] == "add_payment_info"
    assert payment["ecommerce"]["payment_type"] == "PayPal"
    for event in (shipping, payment):
        assert (event["ecommerce"]["currency"], event["ecommerce"]["value"]) == ("EUR", 30.0)
        assert [(i["item_id"], i["item_category"], i["quantity"]) for i in event["ecommerce"]["items"]] == [
            ("sku-1", "Decking", 3)
        ]


def test_an_unknown_method_is_left_out_and_an_empty_cart_sends_nothing():
    snapshot = dict(SHIPPING_PAYMENT, shipping_method=None, payment_method=None)

    assert "shipping_tier" not in build_ga4_add_shipping_info(snapshot)["ecommerce"]
    assert "payment_type" not in build_ga4_add_payment_info(snapshot)["ecommerce"]
    assert build_ga4_add_shipping_info(None) is None
    assert build_ga4_add_payment_info(dict(SHIPPING_PAYMENT, line_items=[])) is None
