from library_api.models.book import Book
from library_api.models.category import Category


def test_category_and_book_relationship(dbsession):
    """Memastikan model Category & Book terhubung melalui ForeignKey dan relationship."""
    category = Category(
        name='Rekayasa Perangkat Lunak',
        slug='rekayasa-perangkat-lunak',
        description='Buku arsitektur dan pengujian perangkat lunak.',
    )
    dbsession.add(category)
    dbsession.flush()

    assert category.id is not None
    assert category.created_at is not None
    assert category.is_active is True

    book = Book(
        title='Clean Architecture',
        author='Robert C. Martin',
        isbn='978-0-13-449416-6',
        price=350000.0,
        stock=7,
        published_year=2017,
        category_id=category.id,
    )
    dbsession.add(book)
    dbsession.flush()

    assert book.id is not None
    assert book.created_at is not None
    assert book.is_active is True
    assert book.category_id == category.id
    assert book.category.slug == 'rekayasa-perangkat-lunak'
    assert len(category.books) == 1
    assert category.books[0].isbn == '978-0-13-449416-6'


def test_seed_initial_data_is_idempotent(dbsession):
    """Memastikan script seeding aman dijalankan lebih dari sekali tanpa duplikasi."""
    from library_api.scripts.initialize_db import seed_initial_data

    seed_initial_data(dbsession)
    dbsession.flush()
    first_cat_count = dbsession.query(Category).count()
    first_book_count = dbsession.query(Book).count()

    seed_initial_data(dbsession)
    dbsession.flush()
    assert dbsession.query(Category).count() == first_cat_count == 3
    assert dbsession.query(Book).count() == first_book_count == 3


def test_home_and_cors_headers(testapp):
    """Memastikan endpoint health check dan preflight CORS bekerja."""
    home_res = testapp.get('/', status=200)
    assert home_res.json['status'] == 'ok'
    assert home_res.json['service'] == 'LibraryAPI'
    assert home_res.headers['Access-Control-Allow-Origin'] == '*'

    opt_res = testapp.options('/api/v1/books', status=200)
    assert 'PUT' in opt_res.headers['Access-Control-Allow-Methods']

