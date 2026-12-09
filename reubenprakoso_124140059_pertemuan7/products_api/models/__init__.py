"""SQLAlchemy models and Pyramid request-scoped sessions."""

import zope.sqlalchemy
from sqlalchemy import engine_from_config
from sqlalchemy.orm import sessionmaker

from .category import Category
from .meta import Base
from .product import Product


def includeme(config):
    """Create the engine and attach a transaction-aware session to requests."""
    settings = config.get_settings()
    engine = settings.get("dbengine") or engine_from_config(
        settings, prefix="sqlalchemy.", future=True
    )
    session_factory = sessionmaker(bind=engine, expire_on_commit=False)
    config.registry["dbsession_factory"] = session_factory
    config.registry["db_engine"] = engine

    def get_dbsession(request):
        session = session_factory()
        zope.sqlalchemy.register(session, transaction_manager=request.tm)
        return session

    config.add_request_method(get_dbsession, "dbsession", reify=True)


__all__ = ["Base", "Category", "Product"]
