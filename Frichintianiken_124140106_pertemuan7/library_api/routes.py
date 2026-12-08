def includeme(config):
    """Configure routes for Library API."""
    config.add_route('home', '/')

    # Category endpoints
    config.add_route('api_v1.categories', '/api/v1/categories')
    config.add_route('api_v1.category', r'/api/v1/categories/{id:\d+}')
    config.add_route('api_v1.category_books', r'/api/v1/categories/{id:\d+}/books')

    # Book endpoints
    config.add_route('api_v1.books', '/api/v1/books')
    config.add_route('api_v1.book', r'/api/v1/books/{id:\d+}')
