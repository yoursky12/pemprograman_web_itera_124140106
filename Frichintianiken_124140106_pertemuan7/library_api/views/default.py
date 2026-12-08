from pyramid.view import view_config


@view_config(route_name='home', renderer='json')
def home_view(request):
    """Health check endpoint."""
    return {
        'status': 'ok',
        'service': 'LibraryAPI',
        'endpoints': {
            'categories': '/api/v1/categories',
            'books': '/api/v1/books',
        },
    }
