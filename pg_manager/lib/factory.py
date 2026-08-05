from pg_manager.lib.client import AsyncPGClient
from pg_manager.lib.base import DBClient

from typing import Literal


def init_client(backend: Literal["asyncpg"]) -> DBClient:
    """Init client backend (library)"""

    if backend == "asyncpg":
        return AsyncPGClient()
