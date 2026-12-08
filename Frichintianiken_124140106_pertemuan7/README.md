# Pertemuan 7 — Basis Data: SQLAlchemy, Alembic & Pyramid (`LibraryAPI`)

## Identitas Praktikan

- **Nama Lengkap:** Frichintia Niken Gita Natasyah
- **NIM:** 124140106
- **Kelas Praktikum:** RB
- **Mata Kuliah:** Pengembangan Aplikasi Web (ITERA)

---

## Deskripsi Aplikasi & Relasi Model

`LibraryAPI` adalah layanan backend REST API untuk pengelolaan **Katalog Buku dan Kategori** yang dibangun menggunakan **Python Pyramid**, **SQLAlchemy ORM**, **Alembic**, **PostgreSQL**, dan **Marshmallow**, dengan arsitektur berlapis (*Models*, *Schemas*, *Services*, *Views*, dan *Migration*).

### Relasi 2 Model (`Category` ↔ `Book`)

Aplikasi ini mengimplementasikan relasi **One-to-Many** antara `Category` dan `Book` (keduanya mewarisi `BaseModel` untuk kolom `id`, `created_at`, dan `updated_at`):

1. **`Category` (`categories`)**
   - Kolom: `id`, `name` (indexed), `slug` (unique, indexed), `description`, `is_active` (soft delete), `created_at`, `updated_at`.
   - Relasi: `books = relationship('Book', back_populates='category', lazy='select')` — satu kategori dapat memiliki banyak buku.
2. **`Book` (`books`)**
   - Kolom: `id`, `title` (indexed), `author` (indexed), `isbn` (unique), `description`, `price`, `stock`, `published_year`, `is_active` (soft delete), `category_id` (`ForeignKey('categories.id', ondelete='RESTRICT')`), `created_at`, `updated_at`.
   - Relasi: `category = relationship('Category', back_populates='books')` — setiap buku wajib merujuk pada satu kategori aktif.

Aturan bisnis pada *Service Layer*:
- Pembuatan dan pembaruan buku memvalidasi bahwa `category_id` merujuk ke kategori yang ada dan aktif (`is_active = True`) serta memastikan `isbn` unik.
- Pembuatan dan pembaruan kategori memastikan `slug` unik dan berformat kebab-case.
- Operasi `DELETE` menerapkan **soft delete** (`is_active = False`). Kategori tidak dapat dihapus jika masih memiliki buku aktif.

---

## Struktur Proyek

```text
Frichintianiken_124140106_pertemuan7/
├── .env.example
├── .gitignore
├── README.md
├── development.ini
├── production.ini
├── testing.ini
├── pytest.ini
├── requirements.txt
├── setup.py
├── library_api/
│   ├── __init__.py          # Entry point Pyramid, JSON renderer, CORS, env switcher
│   ├── routes.py            # Konfigurasi route REST API v1
│   ├── alembic/
│   │   ├── env.py           # Konfigurasi Alembic (.env PostgreSQL & isolasi testing.ini)
│   │   ├── script.py.mako
│   │   └── versions/        # File revisi migrasi database
│   ├── models/
│   │   ├── __init__.py      # Registrasi model, get_database_url(), session factory
│   │   ├── meta.py          # NAMING_CONVENTION & Base metadata
│   │   ├── base.py          # Abstract BaseModel (id, created_at, updated_at)
│   │   ├── category.py      # Model Category
│   │   └── book.py          # Model Book (FK -> categories.id)
│   ├── schemas/
│   │   ├── __init__.py
│   │   ├── category.py      # Validasi & serialisasi Category (Marshmallow)
│   │   └── book.py          # Validasi & serialisasi Book (Marshmallow)
│   ├── services/
│   │   ├── __init__.py
│   │   ├── category.py      # CategoryService (logika bisnis & query)
│   │   └── book.py          # BookService (logika bisnis & query)
│   ├── views/
│   │   ├── __init__.py
│   │   ├── default.py       # Health check endpoint (/)
│   │   ├── notfound.py      # Handler JSON 404
│   │   ├── cors.py          # Preflight OPTIONS handler
│   │   ├── category.py      # CRUD endpoint /api/v1/categories
│   │   └── book.py          # CRUD endpoint /api/v1/books
│   └── scripts/
│       ├── __init__.py
│       └── initialize_db.py # Script seeding data awal (idempoten)
└── tests/
    ├── conftest.py          # Fixture engine SQLite, migrasi Alembic, dbsession, WebTest
    ├── test_models.py       # Unit test model, relasi FK, seeding, & CORS
    ├── test_categories_api.py # Pengujian endpoint CRUD & validasi Category
    └── test_books_api.py    # Pengujian endpoint CRUD, validasi, & relasi Book
```

---

## Langkah Instalasi & Konfigurasi `.env`

Jalankan perintah berikut dari dalam folder `Frichintianiken_124140106_pertemuan7`:

### 1. Buat & Aktifkan Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -e ".[testing]"
```

**macOS / Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -e ".[testing]"
```

### 2. Konfigurasi File `.env`

Salin `.env.example` menjadi `.env`, lalu sesuaikan kredensial PostgreSQL lokal Anda:

```powershell
Copy-Item .env.example .env
```

Isi file `.env`:
```ini
DB_USER=postgres
DB_PASSWORD=postgres
DB_HOST=localhost
DB_PORT=5432
DB_NAME=library_api_db

APP_SECRET=supersecretkey
DEBUG=true
```

### 3. Buat Database PostgreSQL

```sql
psql -U postgres -h localhost
CREATE DATABASE library_api_db;
\q
```

---

## Migrasi Database (Alembic) & Seeding Data Awal

Pastikan berada di root folder `Frichintianiken_124140106_pertemuan7`:

```powershell
# Menerapkan seluruh migrasi ke PostgreSQL
alembic -c development.ini upgrade head

# (Opsional) Cek status revisi saat ini
alembic -c development.ini current

# Mengisi data awal kategori dan buku (aman dijalankan berulang)
python -m library_api.scripts.initialize_db
```

*(Catatan: jika perintah `alembic` langsung diblokir oleh kebijakan Windows, gunakan `python -m alembic -c development.ini upgrade head`.)*

---

## Menjalankan Server Pengembangan (`pserve`)

```powershell
pserve development.ini --reload
```

Server akan berjalan di `http://localhost:6543`.

---

## Daftar Endpoint REST API

### Health Check
| Method | Endpoint | Deskripsi | Status |
| --- | --- | --- | --- |
| `GET` | `/` | Status layanan & daftar endpoint | `200 OK` |

### Categories (`/api/v1/categories`)
| Method | Endpoint | Deskripsi | Status |
| --- | --- | --- | --- |
| `GET` | `/api/v1/categories` | Ambil seluruh kategori aktif | `200 OK` |
| `POST` | `/api/v1/categories` | Buat kategori baru (validasi Marshmallow & slug unik) | `201 Created` |
| `GET` | `/api/v1/categories/{id}` | Detail kategori beserta daftar buku aktif di dalamnya | `200 OK` |
| `PUT` | `/api/v1/categories/{id}` | Perbarui data kategori secara parsial | `200 OK` |
| `DELETE` | `/api/v1/categories/{id}` | Soft delete kategori (ditolak jika masih ada buku aktif) | `204 No Content` |
| `GET` | `/api/v1/categories/{id}/books` | Ambil seluruh buku aktif dalam kategori tertentu | `200 OK` |

### Books (`/api/v1/books`)
| Method | Endpoint | Deskripsi | Status |
| --- | --- | --- | --- |
| `GET` | `/api/v1/books` | Ambil seluruh buku aktif (opsional `?category_id={id}`) | `200 OK` |
| `POST` | `/api/v1/books` | Buat buku baru (validasi Marshmallow, ISBN unik, FK kategori) | `201 Created` |
| `GET` | `/api/v1/books/{id}` | Detail satu buku aktif beserta ringkasan kategorinya | `200 OK` |
| `PUT` | `/api/v1/books/{id}` | Perbarui data buku secara parsial (tanpa mengubah ISBN) | `200 OK` |
| `DELETE` | `/api/v1/books/{id}` | Soft delete buku (`is_active = False`) | `204 No Content` |

### Contoh Pengujian Cepat (`curl`)

```bash
# 1. Buat kategori baru
curl -X POST http://localhost:6543/api/v1/categories \
  -H "Content-Type: application/json" \
  -d '{"name": "Pemrograman Web", "slug": "pemrograman-web", "description": "Buku web"}'

# 2. Buat buku yang berelasi ke kategori id=1
curl -X POST http://localhost:6543/api/v1/books \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Mastering Pyramid",
    "author": "Chris McDonough",
    "isbn": "978-1-4919-0001-1",
    "price": 245000,
    "stock": 10,
    "published_year": 2024,
    "category_id": 1
  }'

# 3. Lihat semua buku & detail kategori
curl http://localhost:6543/api/v1/books
curl http://localhost:6543/api/v1/categories/1
```

---

## Menjalankan Unit Test (`pytest`)

Pengujian menggunakan `testing.ini` (SQLite terisolasi) dan menjalankan migrasi Alembic otomatis sehingga tidak mengganggu database PostgreSQL development:

```powershell
python -m pytest -v
```

Cakupan pengujian (`7 passed`):
- `tests/test_models.py`: relasi `Category` ↔ `Book` (`ForeignKey` & `relationship`), idempotensi `initialize_db.py`, health check, dan header CORS.
- `tests/test_categories_api.py`: CRUD lengkap `/api/v1/categories`, duplikasi `slug`, soft delete, dan validasi Marshmallow.
- `tests/test_books_api.py`: CRUD lengkap `/api/v1/books`, filter `?category_id=`, `/api/v1/categories/{id}/books`, proteksi delete kategori yang masih memiliki buku aktif, duplikasi `isbn`, dan validasi Marshmallow.
