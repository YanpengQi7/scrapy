from __future__ import annotations

import asyncio
from contextlib import asynccontextmanager
from typing import TYPE_CHECKING, Any
from unittest import mock

if TYPE_CHECKING:
    from collections.abc import AsyncGenerator


def mock_google_cloud_storage() -> tuple[Any, Any, Any]:
    """Creates autospec mocks for google-cloud-storage Client, Bucket and Blob
    classes and set their proper return values.
    """
    from google.cloud.storage import Bucket, Client  # noqa: PLC0415

    client_mock = mock.create_autospec(Client)

    bucket_mock = mock.create_autospec(Bucket)
    client_mock.bucket.return_value = bucket_mock

    blob_mock = mock_google_cloud_blob()
    bucket_mock.blob.return_value = blob_mock

    return (client_mock, bucket_mock, blob_mock)


def mock_google_cloud_blob() -> Any:
    """Creates an autospec mock for the google-cloud-storage Blob class."""
    from google.cloud.storage import Blob  # noqa: PLC0415

    return mock.create_autospec(Blob)


@asynccontextmanager
async def silent_server() -> AsyncGenerator[str]:
    """Run an HTTP server that reads requests but never responds, and yield its
    URL."""

    async def read_only(
        reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        while await reader.read(65536):
            pass
        writer.close()

    server = await asyncio.start_server(read_only, "127.0.0.1", 0)
    try:
        yield f"http://127.0.0.1:{server.sockets[0].getsockname()[1]}"
    finally:
        server.close()
