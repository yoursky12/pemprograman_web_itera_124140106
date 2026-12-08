def _create_sample_category(testapp, name='Basis Data', slug='basis-data'):
    res = testapp.post_json(
        '/api/v1/categories',
        {'name': name, 'slug': slug, 'description': 'Kategori uji'},
        status=201,
    )
    return res.json


def test_books_crud_and_category_relation(testapp):
    """Uji lengkap CRUD endpoint /api/v1/books beserta relasinya dengan Category."""
    category = _create_sample_category(testapp)
    cat_id = category['id']

    # 1. POST buat buku baru
    book_payload = {
        'title': 'SQLAlchemy 2.0 in Action',
        'author': 'Mike Bayer',
        'isbn': '978-1-4919-0002-2',
        'description': 'Panduan ORM SQLAlchemy modern.',
        'price': 275000.0,
        'stock': 10,
        'published_year': 2025,
        'category_id': cat_id,
    }
    res = testapp.post_json('/api/v1/books', book_payload, status=201)
    created = res.json
    book_id = created['id']
    assert created['title'] == 'SQLAlchemy 2.0 in Action'
    assert created['category_id'] == cat_id
    assert created['category']['slug'] == 'basis-data'

    # 2. POST dengan ISBN duplikat -> 400 Bad Request
    dup_res = testapp.post_json('/api/v1/books', book_payload, status=400)
    assert 'isbn' in dup_res.json['errors']

    # 3. GET semua buku dan filter ?category_id=
    list_res = testapp.get(f'/api/v1/books?category_id={cat_id}', status=200)
    assert len(list_res.json) == 1
    assert list_res.json[0]['id'] == book_id

    # 4. GET relasi buku melalui /api/v1/categories/{id}/books dan detail kategori
    cat_books_res = testapp.get(f'/api/v1/categories/{cat_id}/books', status=200)
    assert len(cat_books_res.json) == 1
    cat_detail = testapp.get(f'/api/v1/categories/{cat_id}', status=200).json
    assert len(cat_detail['books']) == 1
    assert cat_detail['books'][0]['isbn'] == '978-1-4919-0002-2'

    # 5. Kategori yang masih memiliki buku aktif tidak boleh di-delete
    del_cat_res = testapp.delete(f'/api/v1/categories/{cat_id}', status=400)
    assert 'category' in del_cat_res.json['errors']

    # 6. PUT update parsial buku
    update_res = testapp.put_json(
        f'/api/v1/books/{book_id}',
        {'price': 299000.0, 'stock': 15},
        status=200,
    )
    assert update_res.json['price'] == 299000.0
    assert update_res.json['stock'] == 15
    assert update_res.json['isbn'] == '978-1-4919-0002-2'

    # 7. DELETE (soft delete) buku, lalu kategori kini bisa di-delete
    testapp.delete(f'/api/v1/books/{book_id}', status=204)
    testapp.get(f'/api/v1/books/{book_id}', status=404)
    testapp.delete(f'/api/v1/categories/{cat_id}', status=204)


def test_book_validation_and_invalid_category(testapp):
    """Uji validasi Marshmallow & foreign key category_id tidak valid."""
    # Harga negatif & judul terlalu pendek -> 400
    bad_res = testapp.post_json(
        '/api/v1/books',
        {
            'title': 'X',
            'author': 'Y',
            'isbn': '123',
            'price': -10,
            'category_id': 999,
        },
        status=400,
    )
    assert 'title' in bad_res.json['errors']
    assert 'price' in bad_res.json['errors']

    # Payload valid tetapi category_id tidak ditemukan -> 400
    missing_cat_res = testapp.post_json(
        '/api/v1/books',
        {
            'title': 'Buku Tanpa Kategori',
            'author': 'Penulis Uji',
            'isbn': '978-0-0000-0000-1',
            'price': 50000.0,
            'category_id': 9999,
        },
        status=400,
    )
    assert 'category_id' in missing_cat_res.json['errors']
