===================================
scrapy-download-handlers-incubator
===================================

.. image:: https://img.shields.io/pypi/v/scrapy-download-handlers-incubator.svg
   :target: https://pypi.org/project/scrapy-download-handlers-incubator/
   :alt: PyPI version

.. image:: https://img.shields.io/pypi/pyversions/scrapy-download-handlers-incubator.svg
   :target: https://pypi.org/project/scrapy-download-handlers-incubator/
   :alt: Supported Python versions

.. image:: https://github.com/scrapy-plugins/scrapy-download-handlers-incubator/actions/workflows/tests.yml/badge.svg
   :target: https://github.com/scrapy-plugins/scrapy-download-handlers-incubator/actions/workflows/tests.yml
   :alt: Tests

.. image:: https://codecov.io/gh/scrapy-plugins/scrapy-download-handlers-incubator/branch/main/graph/badge.svg
   :target: https://codecov.io/gh/scrapy-plugins/scrapy-download-handlers-incubator
   :alt: Coverage

Overview
========

This is a collection of semi-official download handlers for Scrapy_. See the
`Scrapy download handler`_ documentation for more information.

They should work and some of them may be later promoted to the official status,
but here they are provided as-is and no support or stability promises are
given. The documentation, including limitations and unsupported features, is
also provided as-is and may be incomplete.

As this code intentionally uses private Scrapy APIs, it specifies a tight
dependency on Scrapy. This version of the package only supports Scrapy 2.20.x.

.. _Scrapy: https://scrapy.org/
.. _Scrapy download handler: https://docs.scrapy.org/en/latest/topics/download-handlers.html

Features overview
=================

The baseline for these handlers is the default Scrapy handler,
``HTTP11DownloadHandler``, which uses Twisted and supports HTTP/1.1. Feature
parity with it is an explicit goal but it's not always possible and not all
possible features are implemented in all handlers (which may change in the
future). Certain popular features not supported by ``HTTP11DownloadHandler``,
like HTTP/2 support, and features unique to some handlers, may or may not be
implemented. Please see the sections for individual handlers for more details.

The following table summarizes the most important differences:

========================= ============ ============ ============= ==================
Handler                   HTTP/2       Proxies      Impersonation TLS implementation
========================= ============ ============ ============= ==================
(HTTP11DownloadHandler)   Not possible Yes          Not possible  ``cryptography``
AiohttpDownloadHandler    Not possible Yes          Not possible  Stdlib ``ssl``
CurlCffiDownloadHandler   Yes          Yes          Yes           ``libcurl``
HttpxDownloadHandler      Yes          Yes          Not possible  Stdlib ``ssl``
NiquestsDownloadHandler   Yes          Yes          Not possible  Stdlib ``ssl``
PyreqwestDownloadHandler  Yes          Not possible Not possible  ``rustls``
WreqDownloadHandler       Yes          Yes          Yes           BoringSSL
========================= ============ ============ ============= ==================

The following basic features are supported by all handlers unless mentioned in
their docs:

* Native asyncio integration without requiring a Twisted reactor
* HTTP/1.1 for ``http`` and ``https`` schemes
* Unified download handler exceptions
* Proxies, including HTTP and HTTPS proxies for HTTP and HTTPS destinations
* Proxy authentication via ``HttpProxyMiddleware``
* IPv6 destinations
* ``DOWNLOAD_MAXSIZE``, ``DOWNLOAD_WARNSIZE`` and the respective request meta
  keys
* ``DOWNLOAD_TIMEOUT`` and the respective request meta key
* ``DOWNLOAD_FAIL_ON_DATALOSS`` and the ``"dataloss"`` flag
* Setting the ``download_latency`` request meta
* ``DOWNLOAD_BIND_ADDRESS``
* ``DOWNLOAD_VERIFY_CERTIFICATES``
* ``headers_received`` and ``bytes_received`` signals
* Not reading the proxy configuration from the environment variables
* Not handling cookies, redirects, compression and other things handled by
  Scrapy itself

Handlers
========

AiohttpDownloadHandler
----------------------

This is an updated copy of the official
``scrapy.core.downloader.handlers._aiohttp.AiohttpDownloadHandler`` handler. It
supports HTTP/1.1 and uses the aiohttp_ library.

Install it with:

.. code:: bash

    pip install scrapy-download-handlers-incubator

Enable it with:

.. code-block:: python

    DOWNLOAD_HANDLERS = {
        "http": "scrapy_download_handlers_incubator.AiohttpDownloadHandler",
        "https": "scrapy_download_handlers_incubator.AiohttpDownloadHandler",
    }

Features and limitations
^^^^^^^^^^^^^^^^^^^^^^^^

============================== ========================================
HTTP proxies                   Yes
SOCKS proxies                  No (not supported by the library)
HTTP/2                         No (not supported by the library)
TLS verbose logging            Yes
``response.ip_address``        Yes
``response.certificate``       Yes (DER bytes)
Per-request ``bindaddress``    No (not supported by the library)
HTTP/1.1 header name case      As written
Proxy certificate verification Follows ``DOWNLOAD_VERIFY_CERTIFICATES``
TLS implementation             Standard library ``ssl``
============================== ========================================

Notable features supported by the library but not implemented:

* DNS resolving settings
* Custom DNS resolvers

.. _aiohttp: https://docs.aiohttp.org/en/stable/

CurlCffiDownloadHandler
-----------------------

This handler supports HTTP/1.1 and HTTP/2 and uses the curl_cffi_ library. It
also supports impersonating TLS, HTTP/2 and header fingerprints of browsers.

Install it with:

.. code:: bash

    pip install scrapy-download-handlers-incubator[curl-cffi]

Enable it with:

.. code-block:: python

    DOWNLOAD_HANDLERS = {
        "http": "scrapy_download_handlers_incubator.CurlCffiDownloadHandler",
        "https": "scrapy_download_handlers_incubator.CurlCffiDownloadHandler",
    }

Features and limitations
^^^^^^^^^^^^^^^^^^^^^^^^

============================== ========================================
HTTP proxies                   Yes
SOCKS proxies                  Yes (SOCKS4, SOCKS5)
HTTP/2                         Yes
HTTP/3                         Yes (but not tested)
TLS verbose logging            No (not supported by the library)
``response.ip_address``        Yes
``response.certificate``       No (not supported by the library)
Per-request ``bindaddress``    No (not supported by the library)
HTTP/1.1 header name case      As written
Proxy certificate verification Follows ``DOWNLOAD_VERIFY_CERTIFICATES``
TLS implementation             ``libcurl``
============================== ========================================

Other limitations:

* ``CONCURRENT_CONNECTIONS_PER_HANDLER`` applies separately to each curl_cffi
  session, and the handler uses separate sessions for different
  ``proxy_headers`` values.

Notable features supported by the library but not implemented:

* Advanced libcurl tunables

Settings
^^^^^^^^

* ``CURL_CFFI_HTTP_VERSION`` (``str``, default: ``"v1"``, corresponding to
  "Enforce HTTP/1.1"): The HTTP version to use. The value is passed directly to
  the library so the possible values are set by
  ``curl_cffi.requests.utils.normalize_http_version()`` and the meanings of the
  underlying constants can be seen in libcurl docs (CURLOPT_HTTP_VERSION_). Set
  this to ``"v2tls"`` or ``"v2"`` to enable HTTP/2 for HTTPS requests or for
  all requests respectively. Set this to ``"v3"`` to enable HTTP/3.
* ``CURL_CFFI_IMPERSONATE`` (``str``, ``dict`` or ``curl_cffi.Fingerprint``,
  default: ``None``): The browser to impersonate. Either a target name
  supported by curl_cffi, e.g. ``"chrome"`` or ``"firefox135"``, or a custom
  fingerprint as a ``curl_cffi.Fingerprint`` object or a dict of its
  arguments.

Request meta keys
^^^^^^^^^^^^^^^^^

* ``curl_cffi_impersonate``: Same as ``CURL_CFFI_IMPERSONATE``, overrides it
  for this request.

Impersonation details
^^^^^^^^^^^^^^^^^^^^^

With HTTP/2 disabled the TLS fingerprint won't match the one of the
impersonated browser, so you should also set ``CURL_CFFI_HTTP_VERSION`` to
``"v2tls"``.

Impersonation adds browser request headers, but headers set by Scrapy override
them. To send the impersonated ``User-Agent``, ``Accept`` and
``Accept-Language`` headers, disable the ones set by Scrapy:

.. code-block:: python

    USER_AGENT = None
    DEFAULT_REQUEST_HEADERS = {}

.. _curl_cffi: https://curl-cffi.readthedocs.io/en/latest/
.. _CURLOPT_HTTP_VERSION: https://curl.se/libcurl/c/CURLOPT_HTTP_VERSION.html

HttpxDownloadHandler
--------------------

This is an updated copy of the official
``scrapy.core.downloader.handlers._httpx.HttpxDownloadHandler`` handler. It
supports HTTP/1.1 and HTTP/2 and uses the httpx2_ library.

Install it with:

.. code:: bash

    pip install scrapy-download-handlers-incubator[httpx]

Enable it with:

.. code-block:: python

    DOWNLOAD_HANDLERS = {
        "http": "scrapy_download_handlers_incubator.HttpxDownloadHandler",
        "https": "scrapy_download_handlers_incubator.HttpxDownloadHandler",
    }

Features and limitations
^^^^^^^^^^^^^^^^^^^^^^^^

============================== ========================================
HTTP proxies                   Yes
SOCKS proxies                  Yes (SOCKS5; requires ``httpx2[socks]``)
HTTP/2                         Yes (requires ``httpx2[http2]``)
HTTP/3                         No (not supported by the library)
TLS verbose logging            Yes
``response.ip_address``        Yes
``response.certificate``       Yes (DER bytes)
Per-request ``bindaddress``    No (not supported by the library)
HTTP/1.1 header name case      As written
Proxy certificate verification Follows ``DOWNLOAD_VERIFY_CERTIFICATES``
TLS implementation             Standard library ``ssl``
============================== ========================================

Other limitations:

* The handler creates a separate connection pool for each proxy URL (due to
  limitations of ``httpx2``) which may lead to higher resource usage when
  using proxy rotation.
* ``DOWNLOAD_BIND_ADDRESS`` is ignored when using SOCKS proxies (due to
  limitations of ``httpx2``).

Notable features supported by the library but not implemented:

* Alternative transports
* Limiting the number of per-proxy connection pool to save resources

Settings
^^^^^^^^

* ``HTTPX_HTTP2_ENABLED`` (``bool``, default: ``False``): Whether to enable
  HTTP/2.

.. _httpx2: https://httpx2.pydantic.dev/

NiquestsDownloadHandler
-----------------------

This handler supports HTTP/1.1 and HTTP/2 and uses the niquests_ library.

Install it with:

.. code:: bash

    pip install scrapy-download-handlers-incubator[niquests]

Enable it with:

.. code-block:: python

    DOWNLOAD_HANDLERS = {
        "http": "scrapy_download_handlers_incubator.NiquestsDownloadHandler",
        "https": "scrapy_download_handlers_incubator.NiquestsDownloadHandler",
    }

Features and limitations
^^^^^^^^^^^^^^^^^^^^^^^^

============================== ==================================================
HTTP proxies                   Yes
SOCKS proxies                  Yes (SOCKS4, SOCKS5; requires ``niquests[socks]``)
HTTP/2                         Yes
HTTP/3                         No (not implemented)
TLS verbose logging            Yes
``response.ip_address``        Yes
``response.certificate``       Yes (DER bytes)
Per-request ``bindaddress``    No (not supported by the library)
HTTP/1.1 header name case      Capitalized in requests, as written in responses
Proxy certificate verification Follows ``DOWNLOAD_VERIFY_CERTIFICATES``
TLS implementation             Standard library ``ssl``
============================== ==================================================

Other limitations:

* ``CONNECTION_KEEPALIVE_TIMEOUT`` is only supported with the value of ``0``,
  and idle connections are closed only when the pool tries to reuse them.

Notable features supported by the library but not implemented:

* Custom DNS resolvers
* HTTP/2 tunables

Settings
^^^^^^^^

* ``NIQUESTS_HTTP2_ENABLED`` (``bool``, default: ``False``): Whether to enable
  HTTP/2.

.. _niquests: https://niquests.readthedocs.io/en/latest/

PyreqwestDownloadHandler
------------------------

This handler supports HTTP/1.1 and HTTP/2 and uses the pyreqwest_ library.

Install it with:

.. code:: bash

    pip install scrapy-download-handlers-incubator[pyreqwest]

Enable it with:

.. code-block:: python

    DOWNLOAD_HANDLERS = {
        "http": "scrapy_download_handlers_incubator.PyreqwestDownloadHandler",
        "https": "scrapy_download_handlers_incubator.PyreqwestDownloadHandler",
    }

Features and limitations
^^^^^^^^^^^^^^^^^^^^^^^^

=========================== =================================
Proxies                     No (not supported by the library)
HTTP/2                      Yes
HTTP/3                      No (not supported by the library)
TLS verbose logging         No (not supported by the library)
``response.ip_address``     No (not supported by the library)
``response.certificate``    No (not supported by the library)
Per-request ``bindaddress`` No (not supported by the library)
HTTP/1.1 header name case   Capitalized in requests,
                            lowercase in responses
TLS implementation          Rust ``rustls``
=========================== =================================

Other limitations:

* ``CONCURRENT_CONNECTIONS_PER_HANDLER`` only limits the connections in use,
  idle connections kept for reuse are not closed to stay within it.
* Requests with non-ASCII header values fail with ``pyreqwest`` 0.17.0 and
  newer.

Notable features supported by the library but not implemented:

* HTTP/2 tunables

Settings
^^^^^^^^

* ``PYREQWEST_HTTP2_ENABLED`` (``bool``, default: ``False``): Whether to enable
  HTTP/2.

.. _pyreqwest: https://markussintonen.github.io/pyreqwest/pyreqwest.html

WreqDownloadHandler
-------------------

This handler supports HTTP/1.1 and HTTP/2 and uses the wreq_ library. It also
supports emulating TLS, HTTP/2 and header fingerprints of browsers and other
clients.

Install it with:

.. code:: bash

    pip install scrapy-download-handlers-incubator[wreq]

Enable it with:

.. code-block:: python

    DOWNLOAD_HANDLERS = {
        "http": "scrapy_download_handlers_incubator.WreqDownloadHandler",
        "https": "scrapy_download_handlers_incubator.WreqDownloadHandler",
    }

Features and limitations
^^^^^^^^^^^^^^^^^^^^^^^^

============================== ========================================
HTTP proxies                   Yes
SOCKS proxies                  Yes (SOCKS4, SOCKS5)
HTTP/2                         Yes
HTTP/3                         No (not supported by the library)
TLS verbose logging            No (not supported by the library)
``response.ip_address``        Yes
``response.certificate``       Yes (DER bytes)
Per-request ``bindaddress``    Yes
HTTP/1.1 header name case      As written in requests (unless
                               emulating), lowercase in responses
Proxy certificate verification Follows ``DOWNLOAD_VERIFY_CERTIFICATES``
TLS implementation             BoringSSL
============================== ========================================

Notable features supported by the library but not implemented:

* DNS resolving settings
* TLS and HTTP/2 tunables
* Client certificates

Settings
^^^^^^^^

* ``WREQ_HTTP2_ENABLED`` (``bool``, default: ``False``): Whether to enable
  HTTP/2.
* ``WREQ_EMULATION`` (``str`` or ``dict``, default: ``None``): The client to
  emulate. Either a name of a ``wreq.Profile`` member, e.g. ``"Chrome149"``,
  or a dict of ``wreq.Emulation`` arguments, with names of ``wreq.Profile``
  and ``wreq.Platform`` members as the ``profile`` and ``platform`` values,
  e.g. ``{"profile": "Chrome149", "platform": "Windows"}``.

Request meta keys
^^^^^^^^^^^^^^^^^

* ``wreq_emulation``: Same as ``WREQ_EMULATION``, overrides it for this
  request.

Emulation details
^^^^^^^^^^^^^^^^^

With HTTP/2 disabled the TLS fingerprint won't match the one of the emulated
browser, so you should also set ``WREQ_HTTP2_ENABLED`` to ``True``.

Emulation adds browser request headers, but headers set by Scrapy override
them. To send the emulated ``User-Agent``, ``Accept`` and ``Accept-Language``
headers, disable the ones set by Scrapy:

.. code-block:: python

    USER_AGENT = None
    DEFAULT_REQUEST_HEADERS = {}

.. _wreq: https://github.com/0x676e67/wreq-python
