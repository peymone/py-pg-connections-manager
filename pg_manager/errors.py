class PGError(Exception):
    """Basic error for PG Manager errors"""

    pass


class PGConnectionNotFoundError(PGError):
    """Postgres connection not found"""

    def __init__(self, id: str):
        messsage = f"Connection with id '{id}' not found"
        super().__init__(messsage)


class PGConnectionEstablishError(PGError):
    """Unable to establish postgres connection"""

    def __init__(self, id: str, dsn: str, attemts: int):
        message = f"Unable to establish connection with id '{id}' for dsn '{dsn}'. Attempts exhausted: {attemts}"
        super().__init__(message)


class PGQueryExecutionError(PGError):
    """Unable to execute query"""

    def __init__(self, id: str, query: str):
        message = f"Unable to execute query for connection with id '{id}': '{query}'"
        super().__init__(message)
