import sys
import transaction
from pyramid.paster import get_appsettings, setup_logging
from sqlalchemy import engine_from_config

from ..models import get_database_url, get_session_factory, get_tm_session
from ..models.book import Book
from ..models.category import Category


def seed_initial_data(dbsession):
    """Menyisipkan data awal kategori dan buku secara idempoten."""
    seed_categories = [
        {
            'name': 'Pemrograman Web',
            'slug': 'pemrograman-web',
            'description': 'Buku pengembangan aplikasi web backend dan frontend.',
        },
        {
            'name': 'Basis Data',
            'slug': 'basis-data',
            'description': 'Buku perancangan basis data relasional, SQL, dan ORM.',
        },
        {
            'name': 'Algoritma & Struktur Data',
            'slug': 'algoritma-struktur-data',
            'description': 'Buku fundamental ilmu komputer dan pemecahan masalah.',
        },
    ]

    category_map = {}
    for cat_data in seed_categories:
        existing = dbsession.query(Category).filter_by(slug=cat_data['slug']).first()
        if not existing:
            existing = Category(**cat_data, is_active=True)
            dbsession.add(existing)
            dbsession.flush()
        category_map[cat_data['slug']] = existing

    seed_books = [
        {
            'title': 'Mastering Pyramid Web Framework',
            'author': 'Chris McDonough',
            'isbn': '978-1-4919-0001-1',
            'description': 'Panduan lengkap membangun REST API modular dengan Python Pyramid.',
            'price': 245000.0,
            'stock': 12,
            'published_year': 2024,
            'category_slug': 'pemrograman-web',
        },
        {
            'title': 'SQLAlchemy 2.0 in Action',
            'author': 'Mike Bayer',
            'isbn': '978-1-4919-0002-2',
            'description': 'Pemodelan ORM, query relasional, dan migrasi skema dengan Alembic.',
            'price': 275000.0,
            'stock': 8,
            'published_year': 2025,
            'category_slug': 'basis-data',
        },
        {
            'title': 'PostgreSQL High Performance',
            'author': 'Gregory Smith',
            'isbn': '978-1-4919-0003-3',
            'description': 'Optimasi indeks, transaksi, dan konfigurasi PostgreSQL modern.',
            'price': 310000.0,
            'stock': 5,
            'published_year': 2023,
            'category_slug': 'basis-data',
        },
    ]

    for book_data in seed_books:
        if not dbsession.query(Book).filter_by(isbn=book_data['isbn']).first():
            slug = book_data['category_slug']
            payload = {k: v for k, v in book_data.items() if k != 'category_slug'}
            book = Book(
                **payload,
                category_id=category_map[slug].id,
                is_active=True,
            )
            dbsession.add(book)


def main(argv=sys.argv):
    config_uri = argv[1] if len(argv) > 1 else 'development.ini'
    setup_logging(config_uri)
    settings = get_appsettings(config_uri)
    if 'testing' not in config_uri:
        settings['sqlalchemy.url'] = get_database_url()

    engine = engine_from_config(settings, 'sqlalchemy.')
    session_factory = get_session_factory(engine)

    with transaction.manager:
        dbsession = get_tm_session(session_factory, transaction.manager)
        seed_initial_data(dbsession)

    print('Seeding data awal LibraryAPI selesai.')


if __name__ == '__main__':
    main()
