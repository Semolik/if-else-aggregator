import uuid
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import Column, String, ForeignKey, func, select
from sqlalchemy.orm import relationship, column_property
from db.session import Base
from sqlalchemy.orm import aliased
from sqlalchemy.orm import backref


class Category(Base):
    __tablename__ = "categories"
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    description = Column(String, nullable=True)
    parent_id = Column(UUID(as_uuid=True), ForeignKey(
        "categories.id", ondelete="SET NULL"), nullable=True)

    subcategories = relationship(
        "Category",
        backref=backref("parent", remote_side=[id]),
        cascade="all, delete-orphan",
        foreign_keys=[parent_id]
    )


_category_alias = aliased(Category)

Category.subcategories_count = column_property(
    select(func.count(_category_alias.id))
    .where(_category_alias.parent_id == Category.id)
    .correlate_except(_category_alias)
    .scalar_subquery()
)
