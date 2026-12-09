"""Category input validation and response serialization."""

from marshmallow import Schema, fields, validate


class CategorySchema(Schema):
    id = fields.Integer(dump_only=True)
    name = fields.String(
        required=True,
        validate=validate.And(validate.Length(min=2, max=80), validate.Regexp(r"\S")),
    )
    description = fields.String(allow_none=True, validate=validate.Length(max=500))


class CategoryUpdateSchema(Schema):
    name = fields.String(
        validate=validate.And(validate.Length(min=2, max=80), validate.Regexp(r"\S"))
    )
    description = fields.String(allow_none=True, validate=validate.Length(max=500))
