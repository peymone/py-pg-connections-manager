<h1 align="center">Postgres Connections Manager</h1>
<h2>About</h2>

Simple postgres connections manager for your projects, features:

- SSH and Tunneling support
- DB Connections managing
- Reconnecting
- Connections keep alive loop

> P.S. Currently works with asyncpg as underlying client, but other clients can be easelly added too

<h2>Usage example</h2>

```python
# Create some configs...
manager_cfg = DBManagerConfig(...)
db_config = DBConfig(...)
con_config = DBConnection(...)

# Init manager object and register connections
manager = DBConnectionsManager(manager_cfg)

# Register connections and connect to DB servers
manager.register([con_config]) # can be many 
await manager.connect(con_config.id)

# Do some nasty stuff in DB
await manager.exec(con_config.id, 'SELECT pg_sleep(300)')

# Close all DB connection
await manager.disconnect_all()
```