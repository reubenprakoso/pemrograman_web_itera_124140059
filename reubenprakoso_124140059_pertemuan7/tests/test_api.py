"""Endpoint tests using an isolated SQLite database and WebTest."""

import pytest
from products_api import main
from products_api.models.meta import Base
from webtest import TestApp


@pytest.fixture
def app(tmp_path):
    database_path = tmp_path / "products-test.sqlite"
    wsgi_app = main({}, **{"sqlalchemy.url": f"sqlite:///{database_path}"})
    engine = wsgi_app.registry["db_engine"]
    Base.metadata.create_all(engine)
    yield TestApp(wsgi_app)
    engine.dispose()


def create_category(app, name="Accessories"):
    response = app.post_json(
        "/api/categories", {"name": name, "description": "Test category"}, status=201
    )
    return response.json["category"]


def test_product_crud_and_category_relationship(app):
    category = create_category(app)
    response = app.post_json(
        "/api/products",
        {
            "category_id": category["id"],
            "name": "Wireless Mouse",
            "description": "Bluetooth mouse",
            "price": 24.99,
            "sku": "MOUSE-01",
        },
        status=201,
    )
    product = response.json["product"]
    product_id = product["id"]

    assert product["category_name"] == "Accessories"
    assert product["category_id"] == category["id"]
    assert app.get(f"/api/products/{product_id}").json["product"]["sku"] == "MOUSE-01"
    assert app.get("/api/products").json["products"][0]["id"] == product_id

    updated = app.put_json(
        f"/api/products/{product_id}", {"price": 19.99}, status=200
    ).json["product"]
    assert updated["price"] == 19.99

    app.delete(f"/api/products/{product_id}", status=204)
    assert app.get("/api/products").json["products"] == []
    app.get(f"/api/products/{product_id}", status=404)


def test_validation_and_category_reference(app):
    category = create_category(app)
    app.post_json(
        "/api/products",
        {"category_id": category["id"], "name": "X", "price": -2, "sku": "A"},
        status=400,
    )
    app.post_json(
        "/api/products",
        {
            "category_id": 9999,
            "name": "Valid Product",
            "price": 2.0,
            "sku": "VALID-01",
        },
        status=400,
    )


def test_cors_preflight(app):
    response = app.options("/api/products", status=200)
    assert response.headers["Access-Control-Allow-Origin"] == "*"
    assert "DELETE" in response.headers["Access-Control-Allow-Methods"]


def test_category_crud_and_protect_referenced_category(app):
    category = create_category(app, "Stationery")
    app.put_json(
        f"/api/categories/{category['id']}", {"name": "Office Supplies"}, status=200
    )
    assert (
        app.get(f"/api/categories/{category['id']}").json["category"]["name"]
        == "Office Supplies"
    )

    app.post_json(
        "/api/products",
        {
            "category_id": category["id"],
            "name": "Notebook",
            "price": 3.5,
            "sku": "NOTE-01",
        },
        status=201,
    )
    app.delete(f"/api/categories/{category['id']}", status=409)

    empty_category = create_category(app, "Empty Category")
    app.delete(f"/api/categories/{empty_category['id']}", status=204)
    app.get(f"/api/categories/{empty_category['id']}", status=404)
