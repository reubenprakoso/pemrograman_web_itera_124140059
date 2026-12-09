"""HTTP views for category CRUD."""

from marshmallow import ValidationError
from pyramid.httpexceptions import (
    HTTPBadRequest,
    HTTPConflict,
    HTTPNoContent,
    HTTPNotFound,
)
from pyramid.view import view_config

from ..schemas.category import CategorySchema, CategoryUpdateSchema
from ..services.category import CategoryService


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


def _category(request):
    try:
        category_id = int(request.matchdict["id"])
    except (TypeError, ValueError):
        return None
    return CategoryService.get(request.dbsession, category_id)


@view_config(route_name="categories_list", renderer="json")
def list_categories(request):
    return {
        "categories": CategorySchema(many=True).dump(
            CategoryService.list(request.dbsession)
        )
    }


@view_config(route_name="categories_add", renderer="json")
def create_category(request):
    try:
        data = CategorySchema().load(_json_payload(request))
    except ValidationError as error:
        raise HTTPBadRequest(json_body={"errors": error.messages})
    data["name"] = data["name"].strip()
    if CategoryService.get_by_name(request.dbsession, data["name"]):
        raise HTTPConflict(json_body={"error": "Category name already exists."})
    category = CategoryService.create(request.dbsession, data)
    request.response.status_int = 201
    return {"category": CategorySchema().dump(category)}


@view_config(route_name="categories_detail", renderer="json")
def get_category(request):
    category = _category(request)
    if category is None:
        raise HTTPNotFound(json_body={"error": "Category not found."})
    return {"category": CategorySchema().dump(category)}


@view_config(route_name="categories_update", renderer="json")
def update_category(request):
    category = _category(request)
    if category is None:
        raise HTTPNotFound(json_body={"error": "Category not found."})
    try:
        data = CategoryUpdateSchema().load(_json_payload(request))
    except ValidationError as error:
        raise HTTPBadRequest(json_body={"errors": error.messages})
    if not data:
        raise HTTPBadRequest(
            json_body={"errors": {"body": ["Provide at least one field to update."]}}
        )
    if "name" in data:
        data["name"] = data["name"].strip()
        if CategoryService.get_by_name(request.dbsession, data["name"], category.id):
            raise HTTPConflict(json_body={"error": "Category name already exists."})
    category = CategoryService.update(request.dbsession, category, data)
    return {"category": CategorySchema().dump(category)}


@view_config(route_name="categories_delete")
def delete_category(request):
    category = _category(request)
    if category is None:
        raise HTTPNotFound(json_body={"error": "Category not found."})
    if CategoryService.has_products(request.dbsession, category.id):
        raise HTTPConflict(json_body={"error": "Category still contains products."})
    CategoryService.delete(request.dbsession, category)
    return HTTPNoContent()
