"""Seed a small category and product catalog for local development."""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from products_api.models import Category, Product


def main():
    load_dotenv()
    database_url = os.environ.get(
        "DATABASE_URL",
        "postgresql+psycopg2://pyramid_user:pyramid_pass@localhost:5432/products_api_db",
    )
    engine = create_engine(database_url)
    with Session(engine) as session, session.begin():
        category = session.scalar(
            select(Category).where(Category.name == "Electronics")
        )
        if category is None:
            category = Category(name="Electronics", description="Electronic devices")
            session.add(category)
            session.flush()
        seed = [
            ("Laptop Premium", "LAPTOP-001", 1299.99),
            ("Wireless Mouse", "MOUSE-001", 29.99),
        ]
        for name, sku, price in seed:
            if session.scalar(select(Product.id).where(Product.sku == sku)) is None:
                session.add(
                    Product(
                        category_id=category.id,
                        name=name,
                        sku=sku,
                        price=price,
                        is_active=True,
                    )
                )
    engine.dispose()


if __name__ == "__main__":
    main()
