import pytest

from app.models.product import Product
from app.models.schemas import ProductCreate, ProductUpdate
from app.services import inventory


def _create(session, sku="SKU-1", name="Widget", quantity=10):
    return inventory.create_product(
        session, ProductCreate(sku=sku, name=name, price=2.5, quantity=quantity)
    )


def test_available_stock_without_reservations_equals_quantity():
    product = Product(sku="X", name="X", price=1.0, quantity=8, reserved=0)
    assert inventory.available_stock(product) == 8


def test_create_product_persists_and_assigns_id(session):
    product = _create(session)
    assert product.id is not None
    assert product.reserved == 0


def test_create_product_with_duplicate_sku_raises(session):
    _create(session, sku="DUP")
    with pytest.raises(inventory.DuplicateSkuError):
        _create(session, sku="DUP", name="Other")


def test_get_missing_product_raises(session):
    with pytest.raises(inventory.ProductNotFoundError):
        inventory.get_product(session, 999)


def test_update_product_changes_only_given_fields(session):
    product = _create(session)
    updated = inventory.update_product(session, product.id, ProductUpdate(name="Gadget"))
    assert updated.name == "Gadget"
    assert updated.price == 2.5


def test_adjust_stock_adds_units(session):
    product = _create(session, quantity=5)
    assert inventory.adjust_stock(session, product.id, 3).quantity == 8


def test_reserve_more_than_available_raises(session):
    product = _create(session, quantity=2)
    with pytest.raises(inventory.InsufficientStockError):
        inventory.reserve_stock(session, product.id, 5)


def test_delete_product_removes_it(session):
    product = _create(session)
    inventory.delete_product(session, product.id)
    with pytest.raises(inventory.ProductNotFoundError):
        inventory.get_product(session, product.id)


def test_single_reservation_keeps_quantity(session):
    product = _create(session, quantity=10)

    reserved = inventory.reserve_stock(session, product.id, 3)

    assert (reserved.quantity, reserved.reserved) == (10, 3)
    assert inventory.available_stock(reserved) == 7


def test_multiple_reservations_accumulate_until_nothing_is_available(session):
    product = _create(session, quantity=10)
    for units in (3, 4, 3):
        inventory.reserve_stock(session, product.id, units)

    with pytest.raises(inventory.InsufficientStockError):
        inventory.reserve_stock(session, product.id, 1)

    session.expire_all()
    stored = inventory.get_product(session, product.id)
    assert (stored.quantity, stored.reserved) == (10, 10)
    assert inventory.available_stock(stored) == 0


def test_adjust_stock_cannot_remove_reserved_units(session):
    product = _create(session, quantity=10)
    inventory.reserve_stock(session, product.id, 4)

    with pytest.raises(inventory.InsufficientStockError):
        inventory.adjust_stock(session, product.id, -7)

    session.expire_all()
    stored = inventory.get_product(session, product.id)
    assert (stored.quantity, stored.reserved) == (10, 4)


def test_adjust_stock_can_remove_every_available_unit(session):
    product = _create(session, quantity=10)
    inventory.reserve_stock(session, product.id, 4)

    adjusted = inventory.adjust_stock(session, product.id, -6)

    assert (adjusted.quantity, adjusted.reserved) == (4, 4)
    assert inventory.available_stock(adjusted) == 0


def test_adjust_stock_can_restock_a_product_with_negative_available(session):
    product = _create(session, quantity=4)
    product.reserved = 6  # left by the old reservation bug; unreachable through the service now
    session.commit()

    adjusted = inventory.adjust_stock(session, product.id, 1)

    assert (adjusted.quantity, adjusted.reserved) == (5, 6)


def test_adjust_stock_cannot_make_quantity_negative(session):
    product = _create(session, quantity=5)

    with pytest.raises(inventory.InsufficientStockError):
        inventory.adjust_stock(session, product.id, -6)

    session.expire_all()
    assert inventory.get_product(session, product.id).quantity == 5


def test_adjust_stock_can_remove_every_unit(session):
    product = _create(session, quantity=5)

    inventory.adjust_stock(session, product.id, -5)

    session.expire_all()
    assert inventory.get_product(session, product.id).quantity == 0


def _search(session, query):
    return [p.sku for p in inventory.search_products(session, query)]


def test_search_matches_part_of_name_or_sku_ignoring_case(session):
    _create(session, sku="WID-001", name="Blue Widget")
    _create(session, sku="WID-002", name="red widget")
    _create(session, sku="GAD-010", name="Gadget Pro")
    _create(session, sku="CUP-001", name="CAFÉ")

    assert _search(session, "wid-00") == ["WID-001", "WID-002"]
    assert _search(session, "gad-010") == ["GAD-010"]
    assert _search(session, "café") == ["CUP-001"]


def test_search_treats_like_wildcards_as_text(session):
    _create(session, sku="A", name="Widget")
    _create(session, sku="B", name="50% Off")
    _create(session, sku="C", name="snake_case")

    assert _search(session, "%") == ["B"]
    assert _search(session, "_") == ["C"]


def test_search_orders_by_name_ignoring_case_then_by_id(session):
    _create(session, sku="C", name="cherry item")
    _create(session, sku="B", name="Banana item")
    _create(session, sku="A1", name="apple item")
    _create(session, sku="A2", name="Apple item")

    assert _search(session, "item") == ["A1", "A2", "B", "C"]
