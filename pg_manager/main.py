# Project imports
from pg_manager.config import DBManagerConfig, DBConnection, ConID
from pg_manager.lib import init_client
import pg_manager.errors as er

# Built-In imports
from asyncio import sleep


class DBConnectionsManager:
    def __init__(self, config: DBManagerConfig) -> None:
        self._db_client = init_client(config.db_client)
        self._ssh_manager = config.ssh_manager
        self._connections: dict[ConID, DBConnection] = dict()
        self._keep_connections_alive = config.keep_connections_alive
        self._keep_connections_alive_period = config.keep_connections_alive_period

    @property
    def keep_alive(self) -> bool:
        return self._keep_connections_alive

    @keep_alive.setter
    def keep_alive(self, value: bool) -> None:
        self._keep_connections_alive = value

    def _get_connection(self, con_id: ConID) -> DBConnection:
        """Get database connection by id or rise error"""

        try:
            return self._connections[con_id]

        except KeyError:
            raise er.PGConnectionNotFoundError(con_id)

    def register(self, connections: list[DBConnection]) -> None:
        """Register database connections in manager"""

        for connection in connections:
            self._connections[connection.id] = connection

    async def unregister(self, con_id: ConID) -> None:
        """Close database connection and unregister it from manager"""

        await self.disconnect(con_id)
        del self._connections[con_id]

    async def unregister_all(self) -> None:
        """Close all database connections and unregister it from manager"""

        await self.disconnect_all()
        self._connections.clear()

    async def connect(self, con_id: ConID) -> None:
        """Connect to registered database connection by id"""

        connection = self._get_connection(con_id)

        # Check if connection with DB already established
        if self._db_client.is_connected(connection.db_id):
            return

        if connection.ssh_cfg:  # Open SSH
            ssh_id = await self._ssh_manager.open_ssh(connection.ssh_cfg)

        if connection.tun_cfg:  # Create tunnel
            tun_id = await self._ssh_manager.open_tunnel(ssh_id, connection.tun_cfg)

        # Connect to database
        await self._db_client.connect(connection.db_cfg)

    async def connect_all(self) -> None:
        """Connect to all registered database connections"""

        for con_id in self._connections:
            await self.connect(con_id)

    async def disconnect(self, con_id: ConID) -> None:
        """Disconnect from specific database (do not unregister it from manager)"""

        connection = self._get_connection(con_id)

        # Close database connection - ignore errors
        await self._db_client.disconnect(connection.db_id)

        if connection.ssh_cfg:  # Close SSH and tunnels
            await self._ssh_manager.close_ssh(connection.ssh_id)

    async def disconnect_all(self) -> None:
        """Disconnect from all registered databases (do not unregister it from manager)"""

        for con_id in self._connections:
            await self.disconnect(con_id)

    async def reconnect(self, con_id: ConID) -> None:
        """Disconnect from database and connect again"""

        await self.disconnect(con_id)
        await self.connect(con_id)

    async def reconnect_all(self) -> None:
        """Disconnect from all registered database and connect again"""

        await self.disconnect_all()
        await self.connect_all()

    async def keep_alive_loop(self) -> None:
        """Check connections status every N seconds and reconnect if needed"""

        while self.keep_alive:
            await sleep(self._keep_connections_alive_period)

            for connection in self._connections.values():
                if self._db_client.is_connected(connection.id):
                    continue

                await self.reconnect(connection.id)

    async def read(self, con_id: ConID, query: str, args: list[list] = None) -> str:
        """Read (select) rows from database"""

        connection = self._get_connection(con_id)

        # Check connection status
        if not self._db_client.is_connected(connection.db_id):
            await self.reconnect(con_id)

        return await self._db_client.read(connection.db_id, query, args)

    async def exec(self, con_id: ConID, query: str, args: list[list] = None) -> str:
        """Execute (insert, update, delete) query in database"""

        connection = self._get_connection(con_id)

        # Check connection status
        if not self._db_client.is_connected(connection.db_id):
            await self.reconnect(con_id)

        return await self._db_client.exec(connection.db_id, query, args)
