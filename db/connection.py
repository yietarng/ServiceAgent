import mysql.connector
from mysql.connector import pooling
from config.settings import settings

_pool: pooling.MySQLConnectionPool | None = None


def get_pool() -> pooling.MySQLConnectionPool:
    global _pool
    if _pool is None:
        _pool = pooling.MySQLConnectionPool(
            pool_name="service_agent_pool",
            pool_size=5,
            host=settings.db_host,
            port=settings.db_port,
            database=settings.db_name,
            user=settings.db_user,
            password=settings.db_password,
            charset="utf8mb4",
        )
    return _pool


def get_connection():
    return get_pool().get_connection()
