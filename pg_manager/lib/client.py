# My modules
from pg_manager.config import DBConnectionConfig
from pg_manager.lib.base import DBClient
import pg_manager.errors as er

# Built-In modules
from asyncio import Lock, sleep

# Third-Party modules
import asyncpg


class AsyncPGClient(DBClient):
    """Client for asyncpg library"""

    def __init__(self):

        self._pools: dict[str, asyncpg.Pool] = dict()
        self._alock = Lock()

    def is_connected(self, id: str) -> bool:
        """Ensure connection with DB is established"""

        pool = self._pools.get(id)
        return pool and not pool.is_closing()

    async def connect(self, cfg: DBConnectionConfig) -> None:
        """Establish connection with database (limited attempts)"""

        connection_id = cfg.get_id()
        asyncpg_cfg = cfg.get_asyncpg_cfg()
        last_error = None

        async with self._alock:  # Connect to database
            for attempt in range(cfg.max_reconn_attemts):
                try:

                    pool = await asyncpg.create_pool(**asyncpg_cfg)
                    self._pools[connection_id] = pool

                except Exception as error:
                    last_error = error

                    # Wait for next attempt (skip last)
                    if attempt < cfg.max_reconn_attemts - 1:
                        await sleep(cfg.reconn_delay)

        if last_error:
            try:
                raise last_error

            except Exception as e:
                raise er.PGConnectionEstablishError(
                    connection_id, asyncpg_cfg["dsn"], cfg.max_reconn_attemts
                ) from e

    async def disconnect(self, id: str) -> None:
        """Close connection with database"""

        async with self._alock:
            try:
                pool = self._pools.pop(id, None)

                if pool:
                    await pool.close()

            except Exception:
                pass

    async def read(self, id: str, query: str, args: list[list] = None) -> list[dict]:
        """Fetch (select) rows from database

        Args:
            id (str): database connection id
            query (str): sql query
            args (list[list], optional): arguments for query. Defaults to None.

        Returns:
            list[dict]: list of rows
        """

        try:
            pool = self._pools.get(id)

            async with pool.acquire() as conn:

                if not args:
                    rows = await conn.fetch(query)

                if args and len(args) == 1:
                    rows = await conn.fetch(query, *args[0])

                if args and len(args) > 1:
                    rows = await conn.fetchmany(query, args)

                return [dict(row) for row in rows]

        except Exception as e:
            raise er.PGQueryExecutionError(id, query) from e

    async def exec(self, id: str, query: str, args: list[list] = None) -> str:
        """Execute (insert, update, delete) query in database

        Args:
            id (str): database connection id
            query (str): sql query
            args (list[list], optional): arguments for query. Defaults to None.

        Returns:
            str: status of operation
        """

        try:

            pool = self._pools.get(id)

            async with pool.acquire() as conn:

                if not args:
                    status = await conn.execute(query)

                if args and len(args) == 1:
                    status = await conn.execute(query, *args[0])

                if args and len(args) > 1:
                    status = await conn.executemany(query, args)

                return status

        except Exception as e:
            raise er.PGQueryExecutionError(id, query) from e
