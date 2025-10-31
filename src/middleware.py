import logging
from aiohttp import web
from logging_config import current_route


logger = logging.getLogger(__name__)


@web.middleware
async def logging_middleware(request: web.Request, handler):
    route_path = request.rel_url.path
    token = current_route.set(route_path)
    try:
        response = await handler(request)
        return response
    finally:
        current_route.reset(token)


def get_bearer_token_from_request(request: web.Request) -> str:
    auth_header = request.headers.get("Authorization", "")
    if not auth_header.startswith("Bearer "):
        return ""
    return auth_header[7:]


def auth_middleware_factory(expected_token: str):
    @web.middleware
    async def auth_middleware(request: web.Request, handler):
        token = get_bearer_token_from_request(request)
        if expected_token and token == expected_token:
            return await handler(request)
        raise web.HTTPUnauthorized(text="Unauthorized", headers={"WWW-Authenticate": "Bearer"})

    return auth_middleware
