"""Boto/botocore helpers"""

from __future__ import annotations

from importlib.util import find_spec
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from scrapy.settings import BaseSettings


def is_aiobotocore_available() -> bool:
    return find_spec("aiobotocore") is not None


def is_botocore_available() -> bool:
    return find_spec("botocore") is not None


def is_aioboto3_available() -> bool:
    return find_spec("aioboto3") is not None


def _get_max_pool_connections(settings: BaseSettings) -> int:
    """Return the maximum number of connections that AWS clients may keep in
    their connection pool.
    """
    return settings.getint("AWS_MAX_POOL_CONNECTIONS") or settings.getint(
        "REACTOR_THREADPOOL_MAXSIZE"
    )


def _disable_expect_continue(client: Any) -> None:
    """Stop an asynchronous S3 *client* from sending an ``Expect: 100-continue``
    header with its uploads.

    aiohttp does not apply the read timeout while it waits for the server to
    answer that header, so a server that never does would block the upload
    forever.
    """
    from botocore.handlers import add_expect_header  # noqa: PLC0415

    client.meta.events.unregister("before-call.s3", add_expect_header)


def _get_timeout_config(upload_timeout: float) -> dict[str, float]:
    """Return the botocore client configuration for *upload_timeout*.

    Connecting takes the same time regardless of the size of the upload, so a
    high *upload_timeout* does not raise the connection timeout over the
    botocore default.
    """
    from botocore.endpoint import DEFAULT_TIMEOUT  # noqa: PLC0415

    return {
        "connect_timeout": min(upload_timeout, DEFAULT_TIMEOUT),
        "read_timeout": upload_timeout,
    }
