"""URL dispatch for the category and product REST resources."""


def includeme(config):
    config.add_route("home", "/")
    for resource in ("categories", "products"):
        config.add_route(f"{resource}_list", f"/api/{resource}", request_method="GET")
        config.add_route(f"{resource}_add", f"/api/{resource}", request_method="POST")
        config.add_route(
            f"{resource}_detail", f"/api/{resource}/{{id:\\d+}}", request_method="GET"
        )
        config.add_route(
            f"{resource}_update", f"/api/{resource}/{{id:\\d+}}", request_method="PUT"
        )
        config.add_route(
            f"{resource}_delete",
            f"/api/{resource}/{{id:\\d+}}",
            request_method="DELETE",
        )
    config.add_route("cors", "/{path:.*}", request_method="OPTIONS")
