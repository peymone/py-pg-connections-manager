<h1 align="center">Postgres Connections Manager</h1>
<h2>About</h2>

Simple postgres connections manager for your projects, features:

- SSH and Tunneling support
- DB Connections managing
- Reconnecting

> P.S. Currently works with asyncpg as underlying client, but other clients can be easelly added too

<h2>Usage example</h2>

```python
# Create manager object
ssh_manager = SSHConnectionManager(recon_attempts=5, recon_delay=1, client="asyncssh")
db_manager = DBConnectionsManager(client="asyncpg", ssh_manager=ssh_manager)

# ... ssh, tunnels and db configs creating

# Establish DB connection and select some data
con_id = await db_manager.connect(db_cfg, ssh_cfg, tun_cfg)
await db_manager.read(con_id, "SELECT * FROM tablename LIMIT 1")

# Close DB connection
await db_manager.disconnect(con_id)
```