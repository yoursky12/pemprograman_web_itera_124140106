from sqlalchemy import Boolean, Column, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Book(BaseModel):
    """Model untuk buku yang berelasi Many-to-One dengan Category."""
    __tablename__ = 'books'

    title = Column(String(150), nullable=False, index=True)
    author = Column(String(100), nullable=False, index=True)
    isbn = Column(String(30), unique=True, nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, nullable=False)
    stock = Column(Integer, default=0, nullable=False)
    published_year = Column(Integer, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Foreign Key ke tabel categories
    category_id = Column(
        Integer,
        ForeignKey('categories.id', ondelete='RESTRICT'),
        nullable=False,
        index=True,
    )

    # Relasi Many-to-One ke Category
    category = relationship('Category', back_populates='books')

    def __repr__(self):
        return f"<Book(title='{self.title}', isbn='{self.isbn}')>"
