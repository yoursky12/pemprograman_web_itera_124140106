from marshmallow import ValidationError
from pyramid.httpexceptions import HTTPBadRequest, HTTPNoContent, HTTPNotFound
from pyramid.view import view_config

from ..schemas.book import BookCreateSchema, BookSchema, BookUpdateSchema
from ..services.book import BookService
from ..services.category import CategoryService


@view_config(route_name='api_v1.books', request_method='GET', renderer='json')
def get_books(request):
    """Ambil seluruh buku aktif (mendukung query param ?category_id=...)."""
    category_id_param = request.params.get('category_id')
    category_id = None
    if category_id_param is not None:
        try:
            category_id = int(category_id_param)
        except ValueError:
            raise HTTPBadRequest(
                json={'errors': {'category_id': ['Must be a valid integer']}}
            )

    books = BookService.get_all_books(request.dbsession, category_id=category_id)
    return BookSchema(many=True).dump(books)


@view_config(route_name='api_v1.books', request_method='POST', renderer='json')
def create_book(request):
    """Buat buku baru dengan validasi Marshmallow, ISBN unik, dan relasi Category."""
    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = BookCreateSchema()
    try:
        book_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    # Cek duplikasi ISBN
    if BookService.get_book_by_isbn(request.dbsession, book_data['isbn']):
        raise HTTPBadRequest(
            json={'errors': {'isbn': ['Book with this ISBN already exists']}}
        )

    # Cek apakah category_id valid dan aktif
    category = CategoryService.get_category_by_id(
        request.dbsession, book_data['category_id']
    )
    if not category or not category.is_active:
        raise HTTPBadRequest(
            json={'errors': {'category_id': ['Active category not found']}}
        )

    book = BookService.create_book(request.dbsession, book_data)
    request.response.status = 201
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='GET', renderer='json')
def get_book(request):
    """Ambil detail satu buku aktif berdasarkan ID."""
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if not book or not book.is_active:
        raise HTTPNotFound()
    return BookSchema().dump(book)


@view_config(route_name='api_v1.book', request_method='PUT', renderer='json')
def update_book(request):
    """Perbarui buku aktif secara parsial."""
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if not book or not book.is_active:
        raise HTTPNotFound()

    try:
        payload = request.json_body
    except ValueError:
        raise HTTPBadRequest(json={'errors': {'body': ['Invalid JSON payload']}})

    schema = BookUpdateSchema()
    try:
        update_data = schema.load(payload)
    except ValidationError as err:
        raise HTTPBadRequest(json={'errors': err.messages})

    if 'category_id' in update_data:
        category = CategoryService.get_category_by_id(
            request.dbsession, update_data['category_id']
        )
        if not category or not category.is_active:
            raise HTTPBadRequest(
                json={'errors': {'category_id': ['Active category not found']}}
            )

    updated_book = BookService.update_book(request.dbsession, book, update_data)
    return BookSchema().dump(updated_book)


@view_config(route_name='api_v1.book', request_method='DELETE')
def delete_book(request):
    """Soft delete buku."""
    book_id = int(request.matchdict['id'])
    book = BookService.get_book_by_id(request.dbsession, book_id)
    if not book or not book.is_active:
        raise HTTPNotFound()

    BookService.delete_book(request.dbsession, book)
    return HTTPNoContent()
