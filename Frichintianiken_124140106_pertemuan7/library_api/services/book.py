from typing import List, Optional
from sqlalchemy.orm import joinedload

from ..models.book import Book


class BookService:
    """Service layer untuk operasi bisnis Book."""

    @staticmethod
    def get_all_books(dbsession, category_id: Optional[int] = None) -> List[Book]:
        """Ambil seluruh buku aktif, opsional difilter berdasarkan category_id."""
        query = (
            dbsession.query(Book)
            .options(joinedload(Book.category))
            .filter(Book.is_active.is_(True))
        )
        if category_id is not None:
            query = query.filter(Book.category_id == category_id)
        return query.order_by(Book.id.asc()).all()

    @staticmethod
    def get_book_by_id(dbsession, book_id: int) -> Optional[Book]:
        """Ambil buku berdasarkan ID beserta relasi kategorinya."""
        return (
            dbsession.query(Book)
            .options(joinedload(Book.category))
            .filter(Book.id == book_id)
            .first()
        )

    @staticmethod
    def get_book_by_isbn(dbsession, isbn: str) -> Optional[Book]:
        """Ambil buku berdasarkan ISBN unik."""
        return dbsession.query(Book).filter(Book.isbn == isbn).first()

    @staticmethod
    def create_book(dbsession, book_data: dict) -> Book:
        """Buat buku baru."""
        book = Book(**book_data)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def update_book(dbsession, book: Book, update_data: dict) -> Book:
        """Perbarui data buku yang sudah ada."""
        for field, value in update_data.items():
            setattr(book, field, value)
        dbsession.add(book)
        dbsession.flush()
        dbsession.refresh(book)
        return book

    @staticmethod
    def delete_book(dbsession, book: Book) -> None:
        """Soft delete buku dengan mengubah is_active menjadi False."""
        book.is_active = False
        dbsession.add(book)
        dbsession.flush()
