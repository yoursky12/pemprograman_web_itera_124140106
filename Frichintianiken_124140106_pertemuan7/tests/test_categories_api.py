def test_categories_crud_lifecycle(testapp):
    """Uji lengkap CRUD endpoint /api/v1/categories."""
    # 1. GET awal (kosong)
    res = testapp.get('/api/v1/categories', status=200)
    assert res.json == []

    # 2. POST buat kategori baru
    create_payload = {
        'name': 'Pemrograman Web',
        'slug': 'pemrograman-web',
        'description': 'Kategori buku web development.',
    }
    res = testapp.post_json('/api/v1/categories', create_payload, status=201)
    created = res.json
    assert created['id'] is not None
    assert created['name'] == 'Pemrograman Web'
    assert created['slug'] == 'pemrograman-web'
    assert created['is_active'] is True
    category_id = created['id']

    # 3. POST dengan slug duplikat -> 400 Bad Request
    dup_res = testapp.post_json('/api/v1/categories', create_payload, status=400)
    assert 'slug' in dup_res.json['errors']

    # 4. GET detail kategori
    detail_res = testapp.get(f'/api/v1/categories/{category_id}', status=200)
    assert detail_res.json['id'] == category_id
    assert detail_res.json['books'] == []

    # 5. PUT update parsial kategori
    update_res = testapp.put_json(
        f'/api/v1/categories/{category_id}',
        {'name': 'Pengembangan Aplikasi Web'},
        status=200,
    )
    assert update_res.json['name'] == 'Pengembangan Aplikasi Web'
    assert update_res.json['slug'] == 'pemrograman-web'

    # 6. DELETE (soft delete) kategori
    testapp.delete(f'/api/v1/categories/{category_id}', status=204)

    # 7. Setelah soft delete, kategori tidak muncul lagi di GET list maupun GET detail
    assert testapp.get('/api/v1/categories', status=200).json == []
    testapp.get(f'/api/v1/categories/{category_id}', status=404)


def test_category_validation_errors(testapp):
    """Uji validasi Marshmallow pada POST /api/v1/categories."""
    res = testapp.post_json(
        '/api/v1/categories',
        {'name': 'A', 'slug': 'Slug Tidak Valid!'},
        status=400,
    )
    assert 'name' in res.json['errors']
    assert 'slug' in res.json['errors']
