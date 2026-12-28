PRODUCT = {"sku": "WID-001", "name": "Blue Widget", "price": 4.99, "quantity": 10}


def _create(client, **overrides):
    response = client.post("/products", json=PRODUCT | overrides)
    assert response.status_code == 201, response.text
    return response.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_create_and_get_product(client):
    created = _create(client)
    assert created["sku"] == "WID-001"
    assert created["quantity"] == 10
    assert created["available"] == 10

    fetched = client.get(f"/products/{created['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Blue Widget"


def test_create_duplicate_sku_returns_409(client):
    _create(client)
    assert client.post("/products", json=PRODUCT).status_code == 409


def test_create_invalid_payload_returns_422(client):
    assert client.post("/products", json=PRODUCT | {"price": -3}).status_code == 422


def test_list_products(client):
    _create(client)
    _create(client, sku="WID-002", name="Red Widget")
    body = client.get("/products").json()
    assert [p["sku"] for p in body] == ["WID-001", "WID-002"]


def test_get_unknown_product_returns_404(client):
    assert client.get("/products/12345").status_code == 404


def test_update_product(client):
    created = _create(client)
    response = client.patch(f"/products/{created['id']}", json={"price": 6.5})
    assert response.status_code == 200
    assert response.json()["price"] == 6.5


def test_delete_product(client):
    created = _create(client)
    assert client.delete(f"/products/{created['id']}").status_code == 204
    assert client.get(f"/products/{created['id']}").status_code == 404


def test_add_stock(client):
    created = _create(client)
    response = client.post(f"/products/{created['id']}/stock", json={"delta": 5})
    assert response.status_code == 200
    assert response.json()["quantity"] == 15


def test_reserve_records_reservation(client):
    created = _create(client)
    response = client.post(f"/products/{created['id']}/reserve", json={"quantity": 3})
    assert response.status_code == 200
    assert response.json()["reserved"] == 3


def test_reserve_too_much_returns_409(client):
    created = _create(client, quantity=1)
    response = client.post(f"/products/{created['id']}/reserve", json={"quantity": 2})
    assert response.status_code == 409


def test_search_by_name_fragment(client):
    _create(client)
    _create(client, sku="GAD-001", name="Gadget")
    body = client.get("/products/search", params={"q": "Widget"}).json()
    assert [p["sku"] for p in body] == ["WID-001"]


def test_openapi_docs_available(client):
    assert client.get("/docs").status_code == 200
    assert "/products" in client.get("/openapi.json").json()["paths"]


def _stock(product):
    return product["quantity"], product["reserved"], product["available"]


def _reserve(client, product_id, quantity):
    return client.post(f"/products/{product_id}/reserve", json={"quantity": quantity})


def test_reservation_reduces_only_available(client):
    created = _create(client)
    response = _reserve(client, created["id"], 3)
    assert response.status_code == 200
    assert _stock(response.json()) == (10, 3, 7)


def test_every_endpoint_reports_available_after_reservation(client):
    url = f"/products/{_create(client)['id']}"
    client.post(f"{url}/reserve", json={"quantity": 3})

    assert _stock(client.get(url).json()) == (10, 3, 7)
    assert _stock(client.get("/products").json()[0]) == (10, 3, 7)
    assert _stock(client.get("/products/search", params={"q": "Widget"}).json()[0]) == (10, 3, 7)
    assert _stock(client.patch(url, json={"price": 6.5}).json()) == (10, 3, 7)
    assert _stock(client.post(f"{url}/stock", json={"delta": 5}).json()) == (15, 3, 12)


def test_rejected_reservation_leaves_product_unchanged(client):
    created = _create(client)
    _reserve(client, created["id"], 3)

    assert _reserve(client, created["id"], 8).status_code == 409
    assert _stock(client.get(f"/products/{created['id']}").json()) == (10, 3, 7)


def test_removing_reserved_units_returns_409(client):
    created = _create(client)
    _reserve(client, created["id"], 4)

    response = client.post(f"/products/{created['id']}/stock", json={"delta": -7})

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough available stock"
    assert _stock(client.get(f"/products/{created['id']}").json()) == (10, 4, 6)


def test_removing_more_units_than_on_hand_returns_409(client):
    url = f"/products/{_create(client, quantity=5)['id']}"

    response = client.post(f"{url}/stock", json={"delta": -6})

    assert response.status_code == 409
    assert response.json()["detail"] == "Not enough available stock"
    assert client.get(url).json()["quantity"] == 5


def test_removing_every_unit_leaves_zero(client):
    url = f"/products/{_create(client, quantity=5)['id']}"

    response = client.post(f"{url}/stock", json={"delta": -5})

    assert response.status_code == 200
    assert response.json()["quantity"] == 0
    assert client.get(url).json()["quantity"] == 0
