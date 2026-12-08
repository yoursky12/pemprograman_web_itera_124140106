from marshmallow import Schema, fields, validate

from .category import CategorySummarySchema


class BookSummarySchema(Schema):
    """Ringkasan buku untuk ditampilkan di dalam detail Category."""
    id = fields.Integer(dump_only=True)
    title = fields.String(dump_only=True)
    author = fields.String(dump_only=True)
    isbn = fields.String(dump_only=True)
    price = fields.Float(dump_only=True)
    stock = fields.Integer(dump_only=True)


class BookSchema(Schema):
    """Schema validasi & serialisasi penuh untuk Book."""
    id = fields.Integer(dump_only=True)
    title = fields.String(required=True, validate=validate.Length(min=2, max=150))
    author = fields.String(required=True, validate=validate.Length(min=2, max=100))
    isbn = fields.String(required=True, validate=validate.Length(min=5, max=30))
    description = fields.String(validate=validate.Length(max=1000), allow_none=True)
    price = fields.Float(required=True, validate=validate.Range(min=0.01))
    stock = fields.Integer(validate=validate.Range(min=0), load_default=0)
    published_year = fields.Integer(
        validate=validate.Range(min=1450, max=2100),
        allow_none=True,
    )
    is_active = fields.Boolean()
    category_id = fields.Integer(required=True, validate=validate.Range(min=1))
    category = fields.Nested(CategorySummarySchema, dump_only=True)
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class BookCreateSchema(BookSchema):
    """Schema untuk pembuatan buku baru (POST)."""
    pass


class BookUpdateSchema(Schema):
    """Schema untuk pembaruan parsial buku (PUT, tanpa mengubah ISBN)."""
    title = fields.String(validate=validate.Length(min=2, max=150))
    author = fields.String(validate=validate.Length(min=2, max=100))
    description = fields.String(validate=validate.Length(max=1000), allow_none=True)
    price = fields.Float(validate=validate.Range(min=0.01))
    stock = fields.Integer(validate=validate.Range(min=0))
    published_year = fields.Integer(
        validate=validate.Range(min=1450, max=2100),
        allow_none=True,
    )
    category_id = fields.Integer(validate=validate.Range(min=1))
    is_active = fields.Boolean()
