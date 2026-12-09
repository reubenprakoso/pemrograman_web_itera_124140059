"""Respond to browser CORS preflight requests."""

from pyramid.view import view_config


@view_config(route_name="cors", renderer="json")
def cors_options(request):
    return {}
