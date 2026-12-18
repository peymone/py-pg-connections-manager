from ssh_manager import SSHConnectionManager, SSHConfig, TunnelConfig

# Built-In imports
from typing import NewType, Literal
from dataclasses import dataclass

DbID = NewType("DbID", str)
ConID = NewType("ConID", str)


@dataclass
class DBManagerConfig:
    db_client: Literal["asyncpg"]
    ssh_manager: SSHConnectionManager
    keep_connections_alive: bool = False
    keep_connections_alive_period: int = 180


@dataclass
class DBConfig:
    host: str
    port: int
    user: str
    dbname: str
    use_ssl: bool
    appname: str = None
    timeout: int = None
    password: str = None

    reconn_delay: int = 1
    min_pool_conn: int = 1
    max_pool_conn: int = 1
    max_reconn_attemts: int = 10

    @property
    def id(self) -> DbID:
        """Get DB connection id from config: user@host:port/dbname"""

        return f"{self.user}@{self.host}:{self.port}/{self.dbname}"

    @property
    def dsn(self) -> str:
        """Get DB connection string from config, example: postgresql://user@host:port/dbname"""

        if self.password is not None:
            userspec = f"{self.user}:{self.password}"
        else:
            userspec = self.user

        connect_url = f"postgresql://{userspec}@{self.host}:{self.port}/{self.dbname}"

        if any([self.appname, self.timeout]):
            connect_url += "?"

            if self.appname:
                connect_url += f"application_name={self.app_name}&"

            if self.timeout:
                connect_url += f"connect_timeout={self.timeout}&"

            connect_url = connect_url.removesuffix("&")

        return connect_url

    @property
    def asyncpg_config(self) -> dict:
        """Get config parsed to asyncpg format"""

        return {
            "dsn": self.dsn,
            "ssl": self.use_ssl,
            "min_size": self.min_pool_conn,
            "max_size": self.max_pool_conn,
        }


@dataclass
class DBConnection:
    db_cfg: DBConfig
    ssh_cfg: SSHConfig | None = None
    tun_cfg: TunnelConfig | None = None

    @property
    def ssh_id(self) -> str:
        return self.ssh_cfg.get_connection_id()

    @property
    def tun_id(self) -> str:
        return self.tun_cfg.get_tunnel_id()

    @property
    def db_id(self) -> DbID:
        return self.db_cfg.id

    @property
    def id(self) -> ConID:
        return f"DB:{self.db_id}|SSH:{self.ssh_id}|TUN:{self.tun_id}"
