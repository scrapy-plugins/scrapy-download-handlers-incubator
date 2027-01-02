# This is only used by tests.test_downloader_handlers_http_base.TestHttpProxyBase

from __future__ import annotations

from typing import TYPE_CHECKING

from .http_base import BaseMockServer, main_factory
from .http_resources import UriResource

if TYPE_CHECKING:
    from twisted.web.server import Request


class ProxyEchoResource(UriResource):
    """Also reports the client IP address, in a response header."""

    def render(self, request: Request) -> bytes | int:
        request.setHeader(b"X-Client-IP", request.getClientAddress().host.encode())
        return super().render(request)


class ProxyEchoMockServer(BaseMockServer):
    module_name = "tests.mockserver.proxy_echo"


main = main_factory(ProxyEchoResource)


if __name__ == "__main__":
    main()
