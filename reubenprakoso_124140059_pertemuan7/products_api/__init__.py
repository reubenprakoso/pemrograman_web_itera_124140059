"""Pyramid application factory for the Products API."""

import os

from dotenv import load_dotenv
from pyramid.config import Configurator
from pyramid.events import NewResponse


def add_cors_headers(event):
    event.response.headers.update(
        {
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET, POST, PUT, DELETE, OPTIONS",
            "Access-Control-Allow-Headers": "Origin, Content-Type, Accept, Authorization",
            "Access-Control-Max-Age": "1728000",
        }
    )


def main(global_config, **settings):
    """Create the WSGI application and register its database and routes."""
    load_dotenv()
    configured_url = settings.get("sqlalchemy.url", "")
    environment_url = os.environ.get("DATABASE_URL")
    if environment_url and not configured_url.startswith("sqlite:"):
        settings["sqlalchemy.url"] = environment_url
    with Configurator(settings=settings) as config:
        config.add_subscriber(add_cors_headers, NewResponse)
        config.include("pyramid_tm")
        config.include(".models")
        config.include(".routes")
        config.scan("products_api.views")
        return config.make_wsgi_app()
