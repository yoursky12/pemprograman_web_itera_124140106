# Import views to register them
from .default import home_view
from .notfound import notfound_view
from .cors import cors_options_view
from .category import (
    get_categories,
    create_category,
    get_category,
    update_category,
    delete_category,
    get_category_books,
)
from .book import (
    get_books,
    create_book,
    get_book,
    update_book,
    delete_book,
)

__all__ = [
    'home_view',
    'notfound_view',
    'cors_options_view',
    'get_categories',
    'create_category',
    'get_category',
    'update_category',
    'delete_category',
    'get_category_books',
    'get_books',
    'create_book',
    'get_book',
    'update_book',
    'delete_book',
]
