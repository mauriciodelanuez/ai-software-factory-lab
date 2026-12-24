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
