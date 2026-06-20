"""
데이터베이스 연결 관리 모듈
DuckDB 커넥션을 생성하고 반환하는 역할을 한다.
"""
import duckdb
from abc import ABC, abstractmethod


class IDatabaseManager(ABC):
    """데이터베이스 연결 관리 인터페이스"""

    @abstractmethod
    def get_connection(self):
        """DuckDB 커넥션 객체 반환"""
        pass

    @abstractmethod
    def close(self) -> None:
        """커넥션 종료"""
        pass


class DatabaseManager(IDatabaseManager):
    """DuckDB 연결 관리 구현체"""

    def __init__(self, db_path: str = "kbo.db"):
        # db_path 파일이 없으면 자동 생성됨
        self._conn = duckdb.connect(db_path)

    def get_connection(self):
        return self._conn

    def close(self) -> None:
        self._conn.close()
