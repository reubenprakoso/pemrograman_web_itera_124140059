"""HTTP views for product CRUD."""

from marshmallow import ValidationError
from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPConflict,
    HTTPNoContent,
    HTTPNotFound,
)
from pyramid.view import view_config

from ..schemas.product import ProductSchema, ProductUpdateSchema
from ..services.product import ProductService


def _json_payload(request):
    try:
        payload = request.json_body
    except (ValueError, TypeError):
        raise HTTPBadRequest(json_body={"errors": {"body": ["Invalid JSON payload."]}})
    if not isinstance(payload, dict):
        raise HTTPBadRequest(
            json_body={"errors": {"body": ["JSON body must be an object."]}}
        )
    return payload


def _product(request):
    try:
        product_id = int(request.matchdict["id"])
    except (TypeError, ValueError):
        return None
    product = ProductService.get(request.dbsession, product_id)
    if product is None or not product.is_active:
        return None
    return product


@view_config(route_name="products_list", renderer="json")
def list_products(request):
    return {
        "products": ProductSchema(many=True).dump(
            ProductService.list(request.dbsession)
        )
    }


@view_config(route_name="products_add", renderer="json")
def create_product(request):
    try:
        data = ProductSchema().load(_json_payload(request))
    except ValidationError as error:
        raise HTTPBadRequest(json_body={"errors": error.messages})
    data["name"] = data["name"].strip()
    data["sku"] = data["sku"].strip()
    if not ProductService.category_exists(request.dbsession, data["category_id"]):
        raise HTTPBadRequest(
            json_body={"errors": {"category_id": ["Category does not exist."]}}
        )
    if ProductService.get_by_sku(request.dbsession, data["sku"]):
        raise HTTPConflict(json_body={"error": "Product SKU already exists."})
    product = ProductService.create(request.dbsession, data)
    request.response.status_int = 201
    return {"product": ProductSchema().dump(product)}


@view_config(route_name="products_detail", renderer="json")
def get_product(request):
    product = _product(request)
    if product is None:
        raise HTTPNotFound(json_body={"error": "Product not found."})
    return {"product": ProductSchema().dump(product)}


@view_config(route_name="products_update", renderer="json")
def update_product(request):
    product = _product(request)
    if product is None:
        raise HTTPNotFound(json_body={"error": "Product not found."})
    try:
        data = ProductUpdateSchema().load(_json_payload(request))
    except ValidationError as error:
        raise HTTPBadRequest(json_body={"errors": error.messages})
    if not data:
        raise HTTPBadRequest(
            json_body={"errors": {"body": ["Provide at least one field to update."]}}
        )
    if "category_id" in data and not ProductService.category_exists(
        request.dbsession, data["category_id"]
    ):
        raise HTTPBadRequest(
            json_body={"errors": {"category_id": ["Category does not exist."]}}
        )
    if "name" in data:
        data["name"] = data["name"].strip()
    if "sku" in data:
        data["sku"] = data["sku"].strip()
        if ProductService.get_by_sku(request.dbsession, data["sku"], product.id):
            raise HTTPConflict(json_body={"error": "Product SKU already exists."})
    product = ProductService.update(request.dbsession, product, data)
    return {"product": ProductSchema().dump(product)}


@view_config(route_name="products_delete")
def delete_product(request):
    product = _product(request)
    if product is None:
        raise HTTPNotFound(json_body={"error": "Product not found."})
    ProductService.delete(request.dbsession, product)
    return HTTPNoContent()
