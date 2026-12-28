from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from pydantic import StringConstraints
from sqlalchemy.orm import Session

from app.database.session import get_session
from app.models.schemas import (
    ProductCreate,
    ProductRead,
    ProductUpdate,
    Reservation,
    StockAdjustment,
)
from app.services import inventory
from app.services.inventory import (
    DuplicateSkuError,
    InsufficientStockError,
    ProductNotFoundError,
)

router = APIRouter(prefix="/products", tags=["products"])

SessionDep = Annotated[Session, Depends(get_session)]


def _not_found(product_id: int) -> HTTPException:
    return HTTPException(status.HTTP_404_NOT_FOUND, f"Product {product_id} not found")


def _insufficient_stock() -> HTTPException:
    return HTTPException(status.HTTP_409_CONFLICT, "Not enough available stock")


@router.post("", response_model=ProductRead, status_code=status.HTTP_201_CREATED)
def create_product(payload: ProductCreate, session: SessionDep) -> ProductRead:
    try:
        product = inventory.create_product(session, payload)
    except DuplicateSkuError as exc:
        raise HTTPException(
            status.HTTP_409_CONFLICT, f"SKU '{payload.sku}' already exists"
        ) from exc
    return inventory.to_read_model(product)


@router.get("", response_model=list[ProductRead])
def list_products(session: SessionDep) -> list[ProductRead]:
    return [inventory.to_read_model(p) for p in inventory.list_products(session)]


@router.get("/search", response_model=list[ProductRead])
def search_products(
    session: SessionDep,
    q: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100), Query()
    ],
) -> list[ProductRead]:
    return [inventory.to_read_model(p) for p in inventory.search_products(session, q)]


@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, session: SessionDep) -> ProductRead:
    try:
        return inventory.to_read_model(inventory.get_product(session, product_id))
    except ProductNotFoundError as exc:
        raise _not_found(product_id) from exc


@router.patch("/{product_id}", response_model=ProductRead)
def update_product(product_id: int, payload: ProductUpdate, session: SessionDep) -> ProductRead:
    try:
        product = inventory.update_product(session, product_id, payload)
    except ProductNotFoundError as exc:
        raise _not_found(product_id) from exc
    return inventory.to_read_model(product)


@router.delete("/{product_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_product(product_id: int, session: SessionDep) -> Response:
    try:
        inventory.delete_product(session, product_id)
    except ProductNotFoundError as exc:
        raise _not_found(product_id) from exc
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@router.post("/{product_id}/stock", response_model=ProductRead)
def adjust_stock(product_id: int, payload: StockAdjustment, session: SessionDep) -> ProductRead:
    try:
        product = inventory.adjust_stock(session, product_id, payload.delta)
    except ProductNotFoundError as exc:
        raise _not_found(product_id) from exc
    except InsufficientStockError as exc:
        raise _insufficient_stock() from exc
    return inventory.to_read_model(product)


@router.post("/{product_id}/reserve", response_model=ProductRead)
def reserve_stock(product_id: int, payload: Reservation, session: SessionDep) -> ProductRead:
    try:
        product = inventory.reserve_stock(session, product_id, payload.quantity)
    except ProductNotFoundError as exc:
        raise _not_found(product_id) from exc
    except InsufficientStockError as exc:
        raise _insufficient_stock() from exc
    return inventory.to_read_model(product)
