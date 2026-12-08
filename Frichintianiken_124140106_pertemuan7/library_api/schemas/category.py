from marshmallow import Schema, fields, validate


class CategorySummarySchema(Schema):
    """Ringkasan kategori untuk ditampilkan di dalam respons Book."""
    id = fields.Integer(dump_only=True)
    name = fields.String(dump_only=True)
    slug = fields.String(dump_only=True)


class CategorySchema(Schema):
    """Schema validasi & serialisasi penuh untuk Category."""
    id = fields.Integer(dump_only=True)
    name = fields.String(required=True, validate=validate.Length(min=2, max=100))
    slug = fields.String(
        required=True,
        validate=[
            validate.Length(min=2, max=100),
            validate.Regexp(
                r'^[a-z0-9]+(?:-[a-z0-9]+)*$',
                error='Slug hanya boleh berisi huruf kecil, angka, dan tanda hubung (-).',
            ),
        ],
    )
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    is_active = fields.Boolean()
    created_at = fields.DateTime(dump_only=True)
    updated_at = fields.DateTime(dump_only=True)


class CategoryCreateSchema(CategorySchema):
    """Schema untuk pembuatan kategori baru (POST)."""
    pass


class CategoryUpdateSchema(Schema):
    """Schema untuk pembaruan parsial kategori (PUT)."""
    name = fields.String(validate=validate.Length(min=2, max=100))
    slug = fields.String(
        validate=[
            validate.Length(min=2, max=100),
            validate.Regexp(
                r'^[a-z0-9]+(?:-[a-z0-9]+)*$',
                error='Slug hanya boleh berisi huruf kecil, angka, dan tanda hubung (-).',
            ),
        ]
    )
    description = fields.String(validate=validate.Length(max=500), allow_none=True)
    is_active = fields.Boolean()


class CategoryDetailSchema(CategorySchema):
    """Schema detail kategori beserta daftar buku aktif yang berelasi."""
    books = fields.Method('get_active_books', dump_only=True)

    def get_active_books(self, obj):
        from .book import BookSummarySchema
        active_books = [book for book in (obj.books or []) if book.is_active]
        return BookSummarySchema(many=True).dump(active_books)
