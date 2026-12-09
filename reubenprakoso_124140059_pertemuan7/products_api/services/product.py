"""Business operations for products."""

from sqlalchemy import select

from ..models import Category, Product


class ProductService:
    @staticmethod
    def list(session):
        statement = (
            select(Product).where(Product.is_active.is_(True)).order_by(Product.id)
        )
        return session.scalars(statement).all()

    @staticmethod
    def get(session, product_id):
        return session.get(Product, product_id)

    @staticmethod
    def get_by_sku(session, sku, exclude_id=None):
        statement = select(Product).where(Product.sku == sku)
        if exclude_id is not None:
            statement = statement.where(Product.id != exclude_id)
        return session.scalars(statement).first()

    @staticmethod
    def category_exists(session, category_id):
        return session.get(Category, category_id) is not None

    @staticmethod
    def create(session, data):
        product = Product(**data)
        session.add(product)
        session.flush()
        return product

    @staticmethod
    def update(session, product, data):
        for field, value in data.items():
            setattr(product, field, value)
        session.flush()
        return product

    @staticmethod
    def delete(session, product):
        product.is_active = False
        session.flush()
