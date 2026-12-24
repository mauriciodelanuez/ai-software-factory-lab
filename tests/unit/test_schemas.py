import pytest
from pydantic import ValidationError

from app.models.schemas import ProductCreate, ProductUpdate, Reservation


def test_product_create_defaults_quantity_to_zero():
    product = ProductCreate(sku="SKU-1", name="Widget", price=1.5)
    assert product.quantity == 0


@pytest.mark.parametrize(
    "overrides",
    [
        {"sku": ""},
        {"name": ""},
        {"price": -1},
        {"quantity": -5},
    ],
)
def test_product_create_rejects_invalid_values(overrides):
    data = {"sku": "SKU-1", "name": "Widget", "price": 1.0, "quantity": 1} | overrides
    with pytest.raises(ValidationError):
        ProductCreate(**data)


def test_product_update_allows_partial_payload():
    update = ProductUpdate(price=9.99)
    assert update.model_dump(exclude_unset=True) == {"price": 9.99}


def test_reservation_requires_positive_quantity():
    with pytest.raises(ValidationError):
        Reservation(quantity=0)
