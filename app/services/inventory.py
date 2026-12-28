from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.product import Product
from app.models.schemas import ProductCreate, ProductRead, ProductUpdate


class InventoryError(Exception):
    """Base class for domain errors raised by the inventory service."""


class ProductNotFoundError(InventoryError):
    pass


class DuplicateSkuError(InventoryError):
    pass


class InsufficientStockError(InventoryError):
    pass


def available_stock(product: Product) -> int:
    """Units that can still be sold or reserved."""
    return product.quantity - product.reserved


def _require_available(product: Product, units: int) -> None:
    """Raise unless `units` can be taken out of the available stock."""
    if units > available_stock(product):
        raise InsufficientStockError(product.id)


def to_read_model(product: Product) -> ProductRead:
    return ProductRead.model_validate(
        {
            "id": product.id,
            "sku": product.sku,
            "name": product.name,
            "description": product.description,
            "price": product.price,
            "quantity": product.quantity,
            "reserved": product.reserved,
            "available": available_stock(product),
            "created_at": product.created_at,
            "updated_at": product.updated_at,
        }
    )


def create_product(session: Session, data: ProductCreate) -> Product:
    product = Product(**data.model_dump(), reserved=0)
    session.add(product)
    try:
        session.commit()
    except IntegrityError as exc:
        session.rollback()
        raise DuplicateSkuError(data.sku) from exc
    session.refresh(product)
    return product


def get_product(session: Session, product_id: int) -> Product:
    product = session.get(Product, product_id)
    if product is None:
        raise ProductNotFoundError(product_id)
    return product


def list_products(session: Session) -> list[Product]:
    return list(session.scalars(select(Product).order_by(Product.id)))


def update_product(session: Session, product_id: int, data: ProductUpdate) -> Product:
    product = get_product(session, product_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    session.commit()
    session.refresh(product)
    return product


def delete_product(session: Session, product_id: int) -> None:
    product = get_product(session, product_id)
    session.delete(product)
    session.commit()


def adjust_stock(session: Session, product_id: int, delta: int) -> Product:
    product = get_product(session, product_id)
    if delta < 0:
        _require_available(product, -delta)
    product.quantity += delta
    session.commit()
    session.refresh(product)
    return product


def reserve_stock(session: Session, product_id: int, quantity: int) -> Product:
    product = get_product(session, product_id)
    _require_available(product, quantity)
    product.reserved += quantity
    session.commit()
    session.refresh(product)
    return product


def search_products(session: Session, query: str) -> list[Product]:
    """Products whose name or SKU contains `query`, ignoring case, ordered by name."""
    # Compared in Python because SQLite only folds the case of ASCII letters.
    needle = query.casefold()
    products = session.scalars(select(Product).order_by(Product.id))
    matches = [p for p in products if needle in p.name.casefold() or needle in p.sku.casefold()]
    return sorted(matches, key=lambda p: p.name.casefold())
