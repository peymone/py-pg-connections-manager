from pg_manager.config import DBConfig, DbID

from abc import ABC, abstractmethod


class DBClient(ABC):
    @abstractmethod
    def is_connected(id: DbID) -> bool:
        """Ensure connection with DB is established"""

        pass

    @abstractmethod
    def connect(cfg: DBConfig) -> None:
        """Establish connection with database"""

        pass

    @abstractmethod
    def disconnect(id: DbID) -> None:
        """Close connection with database"""

        pass

    @abstractmethod
    def read(id: DbID, query: str, args: list[list]) -> list[dict]:
        """Fetch (select) rows from database"""

        pass

    @abstractmethod
    def exec(id: DbID, query: str, args: list[list]) -> str:
        """Execute (insert, update, delete) query in database"""

        pass
