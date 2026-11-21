# My modules
from ssh_manager import SSHConnectionManager, SSHConfig, TunnelConfig
from pg_manager.config import DBConnectionConfig
from pg_manager.lib import init_client
import pg_manager.errors as er

# Built-In modules
from dataclasses import dataclass
from typing import Literal
from asyncio import sleep


@dataclass
class DBConnection:
    db_config: DBConnectionConfig
    ssh_id: str | None
    tun_id: str | None


class DBConnectionsManager:
    def __init__(
        self,
        client: Literal["asyncpg"],
        keep_alive: bool = False,
        keep_alive_reconn_period: float = 0,
        ssh_manager: SSHConnectionManager = None,
    ):
        self._connections: dict[str, DBConnection] = dict()
        self._client = init_client(client)
        self._ssh_manager = ssh_manager
        self.keep_alive = keep_alive
        self.keep_alive_reconn_period = keep_alive_reconn_period

    def _get_connection(self, connection_id: str, remove: bool = False) -> DBConnection:
        """Get connection by id or rise error"""

        if remove:
            connection = self._connections.pop(connection_id, None)
        else:
            connection = self._connections.get(connection_id)

        if not connection:
            raise er.PGConnectionNotFoundError(connection_id)

        return connection

    async def connect(
        self,
        db_config: DBConnectionConfig,
        ssh_config: SSHConfig = None,
        tun_config: TunnelConfig = None,
    ) -> str:
        """Connect to database with provided configs and return connection id"""

        connection_id = db_config.get_id()
        connection = self._connections.get(connection_id)

        # Check if connection already established
        if connection and self._client.is_connected(connection_id):
            return connection_id

        ssh_id = tun_id = None

        if ssh_config:  # Open SSH
            ssh_id = await self._ssh_manager.open_ssh(ssh_config)

        if tun_config:  # Open tunnel
            tun_id = await self._ssh_manager.open_tunnel(ssh_id, tun_config)

        # Connect to database
        await self._client.connect(db_config)
        self._connections[connection_id] = DBConnection(db_config, ssh_id, tun_id)

        return connection_id

    async def reconnect(self, connection_id: str = None) -> None:
        """Disconnect from database and connect again"""

        connection = self._get_connection(connection_id)

        # Disconnect from database server
        await self._client.disconnect(connection_id)

        if connection.ssh_id:  # Reconnect to SSH
            await self._ssh_manager.reopen_ssh_tunnels(connection.ssh_id)

        # Connect to database
        await self._client.connect(connection.db_config)

    async def disconnect(self, connection_id: str) -> None:
        """Disconnect from specific database server"""

        connection = self._get_connection(connection_id, True)

        # Close database connection
        await self._client.disconnect(connection_id)

        if connection.ssh_id:  # Close SSH and tunnels
            await self._ssh_manager.close_ssh(connection.ssh_id)

    async def disconnect_all(self) -> None:
        """Disconnect from all database servers"""

        # Close all databse connections - ignore errors
        for connection_id in self._connections:
            await self._client.disconnect(connection_id)

        # Close all ssh connections
        await self._ssh_manager.close_all()

        self._connections.clear()

    async def keep_alive_loop(self) -> None:
        """Check connections status every N seconds and reconnect if needed"""

        while self.keep_alive:
            await sleep(self.keep_alive_reconn_period)

            for connection_id in self._connections:
                if not self._client.is_connected(connection_id):
                    await self.reconnect(connection_id)

    async def read(self, connection_id: str, query: str, args: list[list] = None):
        """Read (select) rows from database"""

        _ = self._get_connection(connection_id)

        # Check connection status
        if not self._client.is_connected(connection_id):
            await self.reconnect(connection_id)

        return await self._client.read(connection_id, query, args)

    async def exec(self, connection_id: str, query: str, args: list[list] = None):
        """Execute (insert, update, delete) query in database"""

        _ = self._get_connection(connection_id)

        # Check connection status
        if not self._client.is_connected(connection_id):
            await self.reconnect(connection_id)

        return await self._client.exec(connection_id, query, args)
