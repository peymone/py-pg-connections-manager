from pg_manager.config import DBConnectionConfig

from abc import ABC, abstractmethod


class DBClient(ABC):
    @abstractmethod
    def is_connected(id: str) -> bool:
        """Ensure connection with DB is established"""

        pass

    @abstractmethod
    def connect(cfg: DBConnectionConfig) -> None:
        """Establish connection with database"""

        pass

    @abstractmethod
    def disconnect(id: str) -> None:
        """Close connection with database"""

        pass

    @abstractmethod
    def read(id: str, query: str, args: list[list]) -> list[dict]:
        """Fetch (select) rows from database"""

        pass

    @abstractmethod
    def exec(id: str, query: str, args: list[list]) -> str:
        """Execute (insert, update, delete) query in database"""

        pass
