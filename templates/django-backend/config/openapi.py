INTERNAL_PREFIX = "/internal/"


def exclude_internal_endpoints(endpoints, **kwargs):
    """Drop service-to-service integration routes from the public API reference."""
    return [endpoint for endpoint in endpoints if INTERNAL_PREFIX not in endpoint[0]]
