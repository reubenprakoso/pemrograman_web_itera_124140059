"""Business operations for product categories."""

from sqlalchemy import select

from ..models import Category, Product


class CategoryService:
    @staticmethod
    def list(session):
        return session.scalars(select(Category).order_by(Category.id)).all()

    @staticmethod
    def get(session, category_id):
        return session.get(Category, category_id)

    @staticmethod
    def get_by_name(session, name, exclude_id=None):
        statement = select(Category).where(Category.name == name)
        if exclude_id is not None:
            statement = statement.where(Category.id != exclude_id)
        return session.scalars(statement).first()

    @staticmethod
    def create(session, data):
        category = Category(**data)
        session.add(category)
        session.flush()
        return category

    @staticmethod
    def update(session, category, data):
        for field, value in data.items():
            setattr(category, field, value)
        session.flush()
        return category

    @staticmethod
    def has_products(session, category_id):
        return (
            session.scalars(
                select(Product.id).where(Product.category_id == category_id).limit(1)
            ).first()
            is not None
        )

    @staticmethod
    def delete(session, category):
        session.delete(category)
        session.flush()
