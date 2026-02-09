"""ClickHouse client for reading spider database data as pandas.DataFrame."""

from configparser import ConfigParser
from pathlib import Path
from typing import Optional

import clickhouse_connect
import pandas as pd
from clickhouse_connect.driver.client import Client


class ClickHouseClient:
    """ClickHouse client that returns query results as pandas.DataFrame."""

    def __init__(
        self,
        host: str,
        port: str,
        user: str,
        password: str,
        database: str,
    ):
        self.host = host
        self.port = port
        self.user = user
        self.password = password
        self.database = database
        self._client: Optional[Client] = None

    @classmethod
    def from_ini(
        cls,
        config_path: str,
        section: str = "clickhouse",
    ) -> "ClickHouseClient":
        """Create client from .ini configuration file.

        Args:
            config_path: Path to .ini file (e.g. config.ini).
            section: Section name in .ini (default: clickhouse).

        Example .ini:
            [clickhouse]
            host = localhost
            port = 8123
            user = default
            password =
            database = spider
        """
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"Config file not found: {config_path}")

        parser = ConfigParser()
        parser.read(path, encoding="utf-8")

        if not parser.has_section(section):
            raise ValueError(f"Section [{section}] not found in {config_path}")

        cfg = parser[section]
        return cls(
            host=cfg.get("host", "localhost"),
            port=cfg.get("port", "8123"),
            user=cfg.get("user", "default"),
            password=cfg.get("password", ""),
            database=cfg.get("database", "spider"),
        )

    def connect(self) -> Client:
        """Establish database connection."""
        self._client = clickhouse_connect.get_client(
            host=self.host,
            port=int(self.port),
            username=self.user,
            password=self.password,
            database=self.database,
        )
        return self._client

    def close(self) -> None:
        """Release database connection."""
        if self._client:
            self._client.close()
            self._client = None

    def query(self, sql: str) -> pd.DataFrame:
        """Execute query and return result as pandas.DataFrame.

        Args:
            sql: SQL query string.

        Returns:
            pandas.DataFrame with query result columns and rows.

        Raises:
            RuntimeError: If connection is not established.

        Example:
            client = ClickHouseClient.from_ini("config.ini")
            client.connect()
            try:
                df = client.query("SELECT * FROM spider.some_table LIMIT 10")
            finally:
                client.close()
        """
        if not self._client:
            raise RuntimeError("Database connection not established. Call connect() first.")
        return self._client.query_df(sql)
