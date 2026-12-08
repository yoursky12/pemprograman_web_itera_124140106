from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.book import BookSchema
from ..schemas.category import (
    CategoryCreateSchema,
    CategoryDetailSchema,
    CategorySchema,
    CategoryUpdateSchema,
)
from ..services.book import BookService
from ..services.category import CategoryService


@view_config(route_name='api_v1.categories', request_method='GET', renderer='json')
def get_categories(request):
    """Ambil seluruh kategori aktif."""
    categories = CategoryService.get_all_categories(request.dbsession)
    return CategorySchema(many=True).dump(categories)


@view_config(route_name='api_v1.categories', request_method='POST', renderer='json')
def create_category(request):
    """Buat kategori baru."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = CategoryCreateSchema()
    try:
        category_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if CategoryService.get_category_by_slug(request.dbsession, category_data['slug']):
        raise HTTPBadRequest(
            json={'errors': {'slug': ['Category with this slug already exists']}}
        )

    category = CategoryService.create_category(request.dbsession, category_data)
    request.response.status = 201
    return CategorySchema().dump(category)


@view_config(route_name='api_v1.category', request_method='GET', renderer='json')
def get_category(request):
    """Ambil detail kategori beserta buku aktif di dalamnya."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()
    return CategoryDetailSchema().dump(category)


@view_config(route_name='api_v1.category', request_method='PUT', renderer='json')
def update_category(request):
    """Perbarui kategori aktif secara parsial."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()

    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = CategoryUpdateSchema()
    try:
        update_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    new_slug = update_data.get('slug')
    if new_slug and new_slug != category.slug:
        existing = CategoryService.get_category_by_slug(request.dbsession, new_slug)
        if existing:
            raise HTTPBadRequest(
                json={'errors': {'slug': ['Category with this slug already exists']}}
            )

    updated = CategoryService.update_category(request.dbsession, category, update_data)
    return CategorySchema().dump(updated)


@view_config(route_name='api_v1.category', request_method='DELETE')
def delete_category(request):
    """Soft delete kategori (ditolak jika masih memiliki buku aktif)."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()

    if CategoryService.has_active_books(request.dbsession, category_id):
        raise HTTPBadRequest(
            json={
                'errors': {
                    'category': [
                        'Cannot delete category while it still has active books'
                    ]
                }
            }
        )

    CategoryService.delete_category(request.dbsession, category)
    return HTTPNoContent()


@view_config(route_name='api_v1.category_books', request_method='GET', renderer='json')
def get_category_books(request):
    """Ambil seluruh buku aktif yang termasuk dalam kategori tertentu."""
    category_id = int(request.matchdict['id'])
    category = CategoryService.get_category_by_id(request.dbsession, category_id)
    if not category or not category.is_active:
        raise HTTPNotFound()

    books = BookService.get_all_books(request.dbsession, category_id=category_id)
    return BookSchema(many=True).dump(books)
