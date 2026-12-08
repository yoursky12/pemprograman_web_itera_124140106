from sqlalchemy import Boolean, Column, String, Text
from sqlalchemy.orm import relationship

from .base import BaseModel


class Category(BaseModel):
    """Model untuk kategori buku (relasi One-to-Many terhadap Book)."""
    __tablename__ = 'categories'

    name = Column(String(100), nullable=False, index=True)
    slug = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)

    # Relasi One-to-Many: satu kategori memiliki banyak buku
    books = relationship(
        'Book',
        back_populates='category',
        lazy='select',
    )

    def __repr__(self):
        return f"<Category(name='{self.name}', slug='{self.slug}')>"
