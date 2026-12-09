"""Product input validation and response serialization."""

from marshmallow import Schema, fields, validate


class ProductSchema(Schema):
    id = fields.Integer(dump_only=True)
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))
    category_name = fields.Method("get_category_name", dump_only=True)
    name = fields.String(
        required=True,
        validate=validate.And(validate.Length(min=2, max=100), validate.Regexp(r"\S")),
    )
    description = fields.String(allow_none=True, validate=validate.Length(max=1000))
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    sku = fields.String(
        required=True,
        validate=validate.And(validate.Length(min=3, max=50), validate.Regexp(r"\S")),
    )
    is_active = fields.Boolean(dump_only=True)

    @staticmethod
    def get_category_name(product):
        return product.category.name


class ProductUpdateSchema(Schema):
    category_id = fields.Integer(validate=validate.Range(min=1))
    name = fields.String(
        validate=validate.And(validate.Length(min=2, max=100), validate.Regexp(r"\S"))
    )
    description = fields.String(allow_none=True, validate=validate.Length(max=1000))
    price = fields.Float(validate=validate.Range(min=0.01))
    sku = fields.String(
        validate=validate.And(validate.Length(min=3, max=50), validate.Regexp(r"\S"))
    )
