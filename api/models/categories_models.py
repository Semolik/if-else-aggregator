import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, String, ForeignKey
from sqlalchemy.orm import relationship
from db.session import Base


class Category(Base):
    __tablename__ = "categories"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    parent_id = Column(UUID(as_uuid=True), ForeignKey(
        "categories.id", ondelete="SET NULL"), nullable=True)

    parent_id = Column(UUID(as_uuid=True), ForeignKey(
        "categories.id", ondelete="SET NULL"), nullable=True)

    subcategories = relationship(
        "Category",
        primaryjoin="Category.parent_id == Category.id",
        viewonly=True,
    )
