"""
Repository 계층 모듈
추상 인터페이스(ABC)와 DuckDB 구현체를 분리하여 DBMS 교체 용이성 확보
"""
from abc import ABC, abstractmethod
from typing import Optional
import pandas as pd
from database import IDatabaseManager


# ============================================================
# 공통 인터페이스
# ============================================================

class IRepository(ABC):
    """공통 Repository 인터페이스"""

    def __init__(self, db: IDatabaseManager):
        self._con = db.get_connection()

    @abstractmethod
    def create_table(self) -> None:
        """테이블 생성"""
        pass

    @abstractmethod
    def count(self) -> int:
        """테이블 레코드 수 반환"""
        pass


# ============================================================
# 팀(Team) Repository
# ============================================================

class ITeamRepository(IRepository):
    @abstractmethod
    def save(self, df: pd.DataFrame) -> None: pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame: pass

    @abstractmethod
    def find_by_id(self, team_id: int) -> dict: pass


class TeamRepository(ITeamRepository):
    """팀 정보 DuckDB 구현체 - logo_url 컬럼으로 이미지 URL 저장"""

    def create_table(self) -> None:
        self._con.execute("""
            CREATE TABLE IF NOT EXISTS team (
                team_id      INTEGER PRIMARY KEY,  -- 팀 식별자
                name         VARCHAR NOT NULL,      -- 팀명
                city         VARCHAR NOT NULL,      -- 연고지
                founded_year INTEGER,               -- 창단연도
                logo_url     VARCHAR                -- 팀 로고 이미지 URL (이미지 저장)
            )
        """)

    def count(self) -> int:
        return self._con.execute("SELECT COUNT(*) FROM team").fetchone()[0]

    def save(self, df: pd.DataFrame) -> None:
        for _, row in df.iterrows():
            self._con.execute(
                "INSERT INTO team VALUES (?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [int(row["team_id"]), row["name"], row["city"],
                 int(row["founded_year"]), row["logo_url"]]
            )

    def find_all(self) -> pd.DataFrame:
        return self._con.execute(
            "SELECT team_id, name, city, founded_year, logo_url FROM team ORDER BY team_id"
        ).df()

    def find_by_id(self, team_id: int) -> dict:
        row = self._con.execute(
            "SELECT * FROM team WHERE team_id = ?", [team_id]
        ).fetchone()
        if row is None:
            return {}
        return dict(zip(["team_id", "name", "city", "founded_year", "logo_url"], row))


# ============================================================
# 선수(Player) Repository
# ============================================================

class IPlayerRepository(IRepository):
    @abstractmethod
    def save(self, df: pd.DataFrame) -> None: pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame: pass

    @abstractmethod
    def find_by_team_id(self, team_id: Optional[int]) -> pd.DataFrame: pass

    @abstractmethod
    def find_by_id(self, player_id: int) -> dict: pass


class PlayerRepository(IPlayerRepository):
    """선수 정보 DuckDB 구현체 - photo_url 컬럼으로 선수 사진 URL 저장"""

    def create_table(self) -> None:
        self._con.execute("""
            CREATE TABLE IF NOT EXISTS player (
                player_id     INTEGER PRIMARY KEY,  -- 선수 식별자
                name          VARCHAR NOT NULL,      -- 선수명
                position      VARCHAR NOT NULL,      -- 포지션
                jersey_number INTEGER,               -- 등번호
                team_id       INTEGER NOT NULL,      -- 소속팀 FK
                photo_url     VARCHAR,               -- 선수 사진 URL (이미지 저장)
                FOREIGN KEY (team_id) REFERENCES team(team_id)
            )
        """)

    def count(self) -> int:
        return self._con.execute("SELECT COUNT(*) FROM player").fetchone()[0]

    def save(self, df: pd.DataFrame) -> None:
        for _, row in df.iterrows():
            self._con.execute(
                "INSERT INTO player VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [int(row["player_id"]), row["name"], row["position"],
                 int(row["jersey_number"]), int(row["team_id"]), row["photo_url"]]
            )

    def find_all(self) -> pd.DataFrame:
        # player JOIN team - 소속팀명 함께 조회
        return self._con.execute("""
            SELECT p.player_id,
                   p.name          AS player_name,
                   p.position,
                   p.jersey_number,
                   t.name          AS team_name,
                   p.photo_url
            FROM player p
            JOIN team t ON p.team_id = t.team_id
            ORDER BY t.team_id, p.jersey_number
        """).df()

    def find_by_team_id(self, team_id: Optional[int]) -> pd.DataFrame:
        if team_id is None:
            return self.find_all()
        return self._con.execute("""
            SELECT p.player_id,
                   p.name          AS player_name,
                   p.position,
                   p.jersey_number,
                   t.name          AS team_name,
                   p.photo_url
            FROM player p
            JOIN team t ON p.team_id = t.team_id
            WHERE p.team_id = ?
            ORDER BY p.jersey_number
        """, [int(team_id)]).df()

    def find_by_id(self, player_id: int) -> dict:
        row = self._con.execute(
            "SELECT * FROM player WHERE player_id = ?", [player_id]
        ).fetchone()
        if row is None:
            return {}
        return dict(zip(
            ["player_id", "name", "position", "jersey_number", "team_id", "photo_url"], row
        ))


# ============================================================
# 경기(Game) Repository
# ============================================================

class IGameRepository(IRepository):
    @abstractmethod
    def save(self, df: pd.DataFrame) -> None: pass

    @abstractmethod
    def find_all(self) -> pd.DataFrame: pass

    @abstractmethod
    def find_by_id(self, game_id: int) -> dict: pass

    @abstractmethod
    def next_id(self) -> int: pass


class GameRepository(IGameRepository):
    """경기 정보 DuckDB 구현체"""

    def create_table(self) -> None:
        self._con.execute("""
            CREATE TABLE IF NOT EXISTS game (
                game_id      INTEGER PRIMARY KEY,    -- 경기 식별자
                game_date    DATE    NOT NULL,        -- 경기일
                home_team_id INTEGER NOT NULL,        -- 홈팀 FK
                away_team_id INTEGER NOT NULL,        -- 원정팀 FK
                home_score   INTEGER,                 -- 홈팀 점수
                away_score   INTEGER,                 -- 원정팀 점수
                CHECK (home_team_id != away_team_id),
                FOREIGN KEY (home_team_id) REFERENCES team(team_id),
                FOREIGN KEY (away_team_id) REFERENCES team(team_id)
            )
        """)

    def count(self) -> int:
        return self._con.execute("SELECT COUNT(*) FROM game").fetchone()[0]

    def save(self, df: pd.DataFrame) -> None:
        for _, row in df.iterrows():
            self._con.execute(
                "INSERT INTO game VALUES (?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [int(row["game_id"]), str(row["game_date"]),
                 int(row["home_team_id"]), int(row["away_team_id"]),
                 int(row["home_score"]), int(row["away_score"])]
            )

    def find_all(self) -> pd.DataFrame:
        # game을 team과 두 번 JOIN - 홈팀명·원정팀명 + 승리팀 동시 조회
        return self._con.execute("""
            SELECT g.game_id,
                   CAST(g.game_date AS VARCHAR) AS game_date,
                   ht.name  AS home_team,
                   at2.name AS away_team,
                   g.home_score,
                   g.away_score,
                   CASE
                       WHEN g.home_score > g.away_score THEN ht.name
                       WHEN g.home_score < g.away_score THEN at2.name
                       ELSE '무승부'
                   END AS winner
            FROM game g
            JOIN team ht  ON g.home_team_id = ht.team_id
            JOIN team at2 ON g.away_team_id = at2.team_id
            ORDER BY g.game_date DESC
        """).df()

    def find_by_id(self, game_id: int) -> dict:
        row = self._con.execute(
            "SELECT * FROM game WHERE game_id = ?", [game_id]
        ).fetchone()
        if row is None:
            return {}
        return dict(zip(
            ["game_id", "game_date", "home_team_id", "away_team_id",
             "home_score", "away_score"], row
        ))

    def next_id(self) -> int:
        """다음 game_id 반환 (MAX + 1)"""
        return self._con.execute(
            "SELECT COALESCE(MAX(game_id), 0) + 1 FROM game"
        ).fetchone()[0]


# ============================================================
# 선수별 경기 기록(PlayerGameStat) Repository - Relationship 테이블
# ============================================================

class IPlayerGameStatRepository(IRepository):
    @abstractmethod
    def save(self, df: pd.DataFrame) -> None: pass

    @abstractmethod
    def insert_one(self, player_id: int, game_id: int,
                   at_bats: int, hits: int, home_runs: int, rbi: int) -> None: pass

    @abstractmethod
    def find_by_player_id(self, player_id: int) -> pd.DataFrame: pass

    @abstractmethod
    def find_by_game_id(self, game_id: int) -> pd.DataFrame: pass


class PlayerGameStatRepository(IPlayerGameStatRepository):
    """선수별 경기 기록 DuckDB 구현체 (player-game 다대다 관계 테이블)"""

    def create_table(self) -> None:
        self._con.execute("""
            CREATE TABLE IF NOT EXISTS player_game_stat (
                stat_id    INTEGER PRIMARY KEY,
                player_id  INTEGER NOT NULL,                            -- 선수 FK
                game_id    INTEGER NOT NULL,                            -- 경기 FK
                at_bats    INTEGER DEFAULT 0 CHECK (at_bats   >= 0),   -- 타수
                hits       INTEGER DEFAULT 0 CHECK (hits      >= 0),   -- 안타
                home_runs  INTEGER DEFAULT 0 CHECK (home_runs >= 0),   -- 홈런
                rbi        INTEGER DEFAULT 0 CHECK (rbi       >= 0),   -- 타점
                FOREIGN KEY (player_id) REFERENCES player(player_id),
                FOREIGN KEY (game_id)   REFERENCES game(game_id)
            )
        """)

    def count(self) -> int:
        return self._con.execute("SELECT COUNT(*) FROM player_game_stat").fetchone()[0]

    def save(self, df: pd.DataFrame) -> None:
        for _, row in df.iterrows():
            self._con.execute(
                "INSERT INTO player_game_stat VALUES (?, ?, ?, ?, ?, ?, ?) ON CONFLICT DO NOTHING",
                [int(row["stat_id"]), int(row["player_id"]), int(row["game_id"]),
                 int(row["at_bats"]), int(row["hits"]),
                 int(row["home_runs"]), int(row["rbi"])]
            )

    def insert_one(self, player_id: int, game_id: int,
                   at_bats: int, hits: int, home_runs: int, rbi: int) -> None:
        """UI에서 새 경기 기록을 직접 INSERT (CRUD - Create)"""
        next_id = self._con.execute(
            "SELECT COALESCE(MAX(stat_id), 0) + 1 FROM player_game_stat"
        ).fetchone()[0]
        self._con.execute(
            "INSERT INTO player_game_stat VALUES (?, ?, ?, ?, ?, ?, ?)",
            [next_id, player_id, game_id, at_bats, hits, home_runs, rbi]
        )

    def find_by_player_id(self, player_id: int) -> pd.DataFrame:
        return self._con.execute(
            "SELECT * FROM player_game_stat WHERE player_id = ?", [player_id]
        ).df()

    def find_by_game_id(self, game_id: int) -> pd.DataFrame:
        return self._con.execute(
            "SELECT * FROM player_game_stat WHERE game_id = ?", [game_id]
        ).df()


# ============================================================
# 통합 조회(Join) Repository - 4개 테이블 LEFT JOIN + 집계
# ============================================================

class IJoinRepository(ABC):
    """player_game_stat + player + team + game LEFT JOIN 인터페이스"""

    def __init__(self, db: IDatabaseManager):
        self._con = db.get_connection()

    @abstractmethod
    def find_all_stats(self) -> pd.DataFrame: pass

    @abstractmethod
    def find_team_batting_stats(self) -> pd.DataFrame: pass


class JoinRepository(IJoinRepository):
    """통합 조회 DuckDB 구현체"""

    def find_all_stats(self) -> pd.DataFrame:
        """
        player_game_stat 기준 4개 테이블 LEFT JOIN
        요구사항: 세 개 이상의 테이블 LEFT JOIN
        """
        return self._con.execute("""
            SELECT
                p.name                       AS player_name,    -- 선수명
                t.name                       AS team_name,      -- 소속팀
                CAST(g.game_date AS VARCHAR) AS game_date,      -- 경기일
                opp.name                     AS opponent_team,  -- 상대팀
                s.at_bats,                                      -- 타수
                s.hits,                                         -- 안타
                s.home_runs,                                    -- 홈런
                s.rbi                                           -- 타점
            FROM player_game_stat s
            LEFT JOIN player p   ON s.player_id = p.player_id
            LEFT JOIN team   t   ON p.team_id   = t.team_id
            LEFT JOIN game   g   ON s.game_id   = g.game_id
            LEFT JOIN team   opp
                   ON opp.team_id = CASE
                          WHEN g.home_team_id = p.team_id THEN g.away_team_id
                          ELSE g.home_team_id
                      END
            ORDER BY g.game_date DESC
        """).df()

    def find_team_batting_stats(self) -> pd.DataFrame:
        """
        팀별 타격 집계 통계
        GROUP BY + SUM / COUNT / ROUND / NULLIF / COALESCE 활용
        """
        return self._con.execute("""
            SELECT
                t.name                                                         AS team_name,
                COUNT(DISTINCT p.player_id)                                    AS player_count,
                COALESCE(SUM(s.at_bats), 0)                                    AS total_at_bats,
                COALESCE(SUM(s.hits), 0)                                       AS total_hits,
                COALESCE(
                    ROUND(SUM(s.hits) * 1.0 / NULLIF(SUM(s.at_bats), 0), 3),
                    0.000
                )                                                               AS batting_avg,
                COALESCE(SUM(s.home_runs), 0)                                  AS total_home_runs,
                COALESCE(SUM(s.rbi), 0)                                        AS total_rbi
            FROM team t
            LEFT JOIN player p ON t.team_id = p.team_id
            LEFT JOIN player_game_stat s ON p.player_id = s.player_id
            GROUP BY t.team_id, t.name
            ORDER BY batting_avg DESC, total_home_runs DESC
        """).df()
