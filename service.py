"""
Service 계층 모듈
비즈니스 로직 처리 및 초기 데이터 삽입 담당
Controller(UI)와 Repository(DB) 사이의 중간 계층
"""
from typing import Optional
import pandas as pd
from database import IDatabaseManager
from repository import (
    TeamRepository, PlayerRepository,
    GameRepository, PlayerGameStatRepository, JoinRepository,
)


class KBOService:
    """KBO 야구 경기 관리 서비스"""

    def __init__(self, db: IDatabaseManager):
        self._db = db
        self.team_repo   = TeamRepository(db)
        self.player_repo = PlayerRepository(db)
        self.game_repo   = GameRepository(db)
        self.stat_repo   = PlayerGameStatRepository(db)
        self.join_repo   = JoinRepository(db)

    # --------------------------------------------------------
    # UC-01: 시스템 초기화 - 테이블 생성 및 샘플 데이터 삽입
    # --------------------------------------------------------
    def initialize(self) -> None:
        """테이블 생성 후 데이터가 없을 때 샘플 KBO 데이터 삽입"""
        # FK 참조 순서대로 테이블 생성
        self.team_repo.create_table()
        self.player_repo.create_table()
        self.game_repo.create_table()
        self.stat_repo.create_table()

        # 레코드가 없을 때만 샘플 데이터 삽입
        if self.team_repo.count() == 0:
            self._insert_sample_teams()
        if self.player_repo.count() == 0:
            self._insert_sample_players()
        if self.game_repo.count() == 0:
            self._insert_sample_games()
        if self.stat_repo.count() == 0:
            self._insert_sample_stats()

    def _insert_sample_teams(self) -> None:
        """KBO 10개 구단 데이터 삽입 - logo_url에 팀 로고 이미지 경로 저장
        (이미지는 assets/images 폴더에 저장된 로컬 파일 경로를 DB에 보관)"""
        rows = [
            (1,  "KIA 타이거즈",  "광주", 1982),
            (2,  "삼성 라이온즈", "대구", 1982),
            (3,  "LG 트윈스",    "서울", 1990),
            (4,  "두산 베어스",  "서울", 1982),
            (5,  "KT 위즈",     "수원", 2015),
            (6,  "SSG 랜더스",  "인천", 2000),
            (7,  "롯데 자이언츠","부산", 1975),
            (8,  "한화 이글스",  "대전", 1986),
            (9,  "NC 다이노스",  "창원", 2013),
            (10, "키움 히어로즈","서울", 2008),
        ]
        teams = pd.DataFrame(
            [(tid, name, city, year, f"/images/team_{tid}.png")
             for (tid, name, city, year) in rows],
            columns=["team_id", "name", "city", "founded_year", "logo_url"]
        )
        self.team_repo.save(teams)

    def _insert_sample_players(self) -> None:
        """KBO 선수 데이터 삽입 - photo_url에 선수 사진 이미지 경로 저장
        (이미지는 assets/images 폴더에 저장된 로컬 파일 경로를 DB에 보관)"""
        rows = [
            (1,  "이창진", "1루수",   24, 1),
            (2,  "최형우", "지명타자", 34, 1),
            (3,  "구자욱", "외야수",   8, 2),
            (4,  "김지찬", "내야수",  33, 2),
            (5,  "오스틴", "1루수",   56, 3),
            (6,  "홍창기", "외야수",  50, 3),
            (7,  "양의지", "포수",    25, 4),
            (8,  "허경민", "3루수",    4, 4),
            (9,  "강백호", "1루수",   29, 5),
            (10, "오재일", "지명타자",  6, 5),
            (11, "최정",   "3루수",   44, 6),
            (12, "추신수", "외야수",  17, 6),
            (13, "전준우", "외야수",  31, 7),
            (14, "노진혁", "유격수",  12, 7),
            (15, "채은성", "외야수",  51, 8),
            (16, "노시환", "3루수",   26, 8),
            (17, "손아섭", "외야수",   3, 9),
            (18, "박민우", "2루수",    1, 9),
            (19, "이정후", "외야수",  51, 10),
            (20, "김혜성", "유격수",   7, 10),
        ]
        players = pd.DataFrame(
            [(pid, name, pos, num, tid, f"/images/player_{pid}.png")
             for (pid, name, pos, num, tid) in rows],
            columns=["player_id", "name", "position", "jersey_number",
                     "team_id", "photo_url"]
        )
        self.player_repo.save(players)

    def _insert_sample_games(self) -> None:
        """2026 시즌 KBO 샘플 경기 데이터 삽입"""
        games = pd.DataFrame([
            (1,  "2026-05-01", 1, 2,  5, 3),
            (2,  "2026-05-01", 3, 4,  2, 7),
            (3,  "2026-05-02", 5, 6,  4, 4),
            (4,  "2026-05-03", 7, 8,  6, 1),
            (5,  "2026-05-03", 9, 10, 3, 5),
            (6,  "2026-05-05", 2, 3,  8, 2),
            (7,  "2026-05-06", 4, 5,  1, 3),
            (8,  "2026-05-07", 6, 7,  5, 4),
            (9,  "2026-05-08", 8, 9,  0, 2),
            (10, "2026-05-09", 10, 1, 4, 6),
            (11, "2026-05-10", 1, 3,  3, 3),
            (12, "2026-05-11", 2, 4,  7, 5),
            (13, "2026-05-12", 5, 7,  2, 4),
            (14, "2026-05-13", 6, 8,  9, 1),
            (15, "2026-05-14", 9, 1,  4, 5),
        ], columns=["game_id", "game_date", "home_team_id", "away_team_id",
                    "home_score", "away_score"])
        self.game_repo.save(games)

    def _insert_sample_stats(self) -> None:
        """선수별 경기 기록 샘플 데이터 삽입"""
        stats = pd.DataFrame([
            (1,  1,  1,  4, 2, 1, 3),
            (2,  2,  1,  3, 1, 0, 1),
            (3,  3,  1,  4, 0, 0, 0),
            (4,  4,  1,  4, 1, 0, 0),
            (5,  5,  2,  4, 3, 1, 2),
            (6,  6,  2,  3, 2, 0, 1),
            (7,  7,  2,  4, 1, 0, 2),
            (8,  8,  2,  4, 2, 1, 3),
            (9,  9,  3,  4, 2, 0, 1),
            (10, 10, 3,  3, 1, 1, 2),
            (11, 11, 3,  4, 3, 1, 3),
            (12, 12, 4,  4, 1, 0, 0),
            (13, 13, 4,  4, 2, 1, 2),
            (14, 14, 4,  3, 0, 0, 0),
            (15, 15, 5,  4, 1, 0, 1),
            (16, 16, 5,  4, 2, 1, 4),
            (17, 17, 6,  3, 1, 0, 0),
            (18, 18, 6,  4, 2, 0, 1),
            (19, 19, 7,  4, 3, 1, 2),
            (20, 20, 7,  4, 1, 0, 0),
            (21, 1,  10, 4, 2, 0, 1),
            (22, 2,  10, 3, 1, 1, 3),
            (23, 9,  7,  4, 0, 0, 0),
            (24, 11, 8,  4, 2, 1, 2),
            (25, 19, 5,  3, 1, 0, 0),
        ], columns=["stat_id", "player_id", "game_id", "at_bats", "hits",
                    "home_runs", "rbi"])
        self.stat_repo.save(stats)

    # --------------------------------------------------------
    # UC-02: 팀 목록 조회
    # --------------------------------------------------------
    def get_teams(self) -> pd.DataFrame:
        return self.team_repo.find_all()

    # --------------------------------------------------------
    # UC-03 / UC-04: 선수 목록 조회 및 팀별 필터링
    # --------------------------------------------------------
    def get_players(self, team_id: Optional[int] = None) -> pd.DataFrame:
        return self.player_repo.find_by_team_id(team_id)

    def get_all_players_simple(self) -> pd.DataFrame:
        """선수 ID, 이름만 간단 조회 (드롭다운용)"""
        return self.player_repo.find_all()[["player_id", "player_name", "team_name"]]

    # --------------------------------------------------------
    # UC-05: 경기 결과 조회
    # --------------------------------------------------------
    def get_games(self) -> pd.DataFrame:
        return self.game_repo.find_all()

    def get_all_games_simple(self) -> pd.DataFrame:
        """경기 ID, 날짜, 팀 간단 조회 (드롭다운용)"""
        df = self.game_repo.find_all()
        df["label"] = df["game_date"] + " " + df["home_team"] + " vs " + df["away_team"]
        return df[["game_id", "label"]]

    # --------------------------------------------------------
    # UC-06: 통합 기록 조회 (4개 테이블 LEFT JOIN)
    # --------------------------------------------------------
    def get_join_stats(self) -> pd.DataFrame:
        return self.join_repo.find_all_stats()

    # --------------------------------------------------------
    # UC-07: 팀별 타격 집계 통계 (GROUP BY 집계)
    # --------------------------------------------------------
    def get_team_batting_stats(self) -> pd.DataFrame:
        return self.join_repo.find_team_batting_stats()

    # --------------------------------------------------------
    # UC-08: 경기 기록 추가 (INSERT)
    # --------------------------------------------------------
    def add_stat(self, player_id: int, game_id: int,
                 at_bats: int, hits: int, home_runs: int, rbi: int) -> str:
        """새 경기 기록 INSERT - 유효성 검사 포함"""
        if hits > at_bats:
            return "오류: 안타 수는 타수를 초과할 수 없습니다."
        if home_runs > hits:
            return "오류: 홈런 수는 안타 수를 초과할 수 없습니다."
        try:
            self.stat_repo.insert_one(player_id, game_id,
                                      at_bats, hits, home_runs, rbi)
            return "경기 기록이 성공적으로 추가되었습니다."
        except Exception as e:
            return f"오류: {e}"
