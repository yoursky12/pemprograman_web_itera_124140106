from typing import List, Optional

from ..models.book import Book
from ..models.category import Category


class CategoryService:
    """Service layer untuk operasi bisnis Category."""

    @staticmethod
    def get_all_categories(dbsession) -> List[Category]:
        """Ambil seluruh kategori yang aktif."""
        return (
            dbsession.query(Category)
            .filter(Category.is_active.is_(True))
            .order_by(Category.id.asc())
            .all()
        )

    @staticmethod
    def get_category_by_id(dbsession, category_id: int) -> Optional[Category]:
        """Ambil kategori berdasarkan ID."""
        return dbsession.get(Category, category_id)

    @staticmethod
    def get_category_by_slug(dbsession, slug: str) -> Optional[Category]:
        """Ambil kategori berdasarkan slug unik."""
        return dbsession.query(Category).filter(Category.slug == slug).first()

    @staticmethod
    def has_active_books(dbsession, category_id: int) -> bool:
        """Cek apakah kategori masih memiliki buku aktif."""
        return (
            dbsession.query(Book)
            .filter(Book.category_id == category_id, Book.is_active.is_(True))
            .first()
            is not None
        )

    @staticmethod
    def create_category(dbsession, category_data: dict) -> Category:
        """Buat kategori baru."""
        category = Category(**category_data)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def update_category(dbsession, category: Category, update_data: dict) -> Category:
        """Perbarui data kategori yang sudah ada."""
        for field, value in update_data.items():
            setattr(category, field, value)
        dbsession.add(category)
        dbsession.flush()
        return category

    @staticmethod
    def delete_category(dbsession, category: Category) -> None:
        """Soft delete kategori dengan mengubah is_active menjadi False."""
        category.is_active = False
        dbsession.add(category)
        dbsession.flush()
