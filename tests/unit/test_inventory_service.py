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
