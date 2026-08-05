from dataclasses import dataclass


@dataclass
class DBConnectionConfig:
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

    def get_dsn(self) -> str:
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

    def get_id(self) -> str:
        """Get DB connection id from config: user@host:port/dbname"""

        return f"{self.user}@{self.host}:{self.port}/{self.dbname}"

    def get_asyncpg_cfg(self) -> dict:
        """Get config parsed to asyncpg format"""

        return {
            "dsn": self.get_dsn(),
            "ssl": self.use_ssl,
            "min_size": self.min_pool_conn,
            "max_size": self.max_pool_conn,
        }
