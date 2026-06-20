"""
KBO 야구 경기 관리 시스템 - 메인 진입점
Flet 프레임워크 기반 데스크톱 GUI 애플리케이션
탭: 팀 목록 / 선수 목록 / 경기 결과 / Join 통합 조회 / 팀별 통계 / 기록 추가
"""
import flet as ft
from database import DatabaseManager
from service import KBOService


# ============================================================
# 공통 헬퍼
# ============================================================

def make_header(text: str, sub: str = "") -> ft.Column:
    """섹션 헤더 (제목 + 부제목)"""
    items = [ft.Text(text, size=20, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_800)]
    if sub:
        items.append(ft.Text(sub, size=12, color=ft.Colors.GREY_600, italic=True))
    return ft.Column(items, spacing=2)


def make_data_table(columns: list, rows_data: list) -> ft.DataTable:
    """DataTable 생성 헬퍼"""
    return ft.DataTable(
        columns=[
            ft.DataColumn(ft.Text(col, weight=ft.FontWeight.BOLD, size=13))
            for col in columns
        ],
        rows=[
            ft.DataRow(cells=[ft.DataCell(ft.Text(str(cell), size=13)) for cell in row])
            for row in rows_data
        ],
        border=ft.Border.all(1, ft.Colors.GREY_300),
        border_radius=8,
        vertical_lines=ft.BorderSide(1, ft.Colors.GREY_200),
        heading_row_color=ft.Colors.BLUE_50,
        heading_row_height=42,
        data_row_max_height=46,
        column_spacing=20,
    )


# ============================================================
# UC-02: 팀 목록 화면 - 이미지(logo_url) 출력
# ============================================================

def build_team_view(service: KBOService) -> ft.Column:
    """팀 목록 조회 화면 - DB의 logo_url을 ft.Image로 출력"""
    df = service.get_teams()
    cards = []

    for _, row in df.iterrows():
        # DB logo_url 컬럼 → ft.Image로 팀 로고 출력
        logo = ft.Image(
            src=str(row["logo_url"]),
            width=64,
            height=64,
            fit=ft.BoxFit.CONTAIN,
            error_content=ft.Icon(
                ft.Icons.SPORTS_BASEBALL,
                size=40,
                color=ft.Colors.GREY_400,
            ),
        )
        info = ft.Column([
            ft.Text(str(row["name"]), size=14, weight=ft.FontWeight.BOLD),
            ft.Text(f"연고지: {row['city']}", size=12, color=ft.Colors.GREY_700),
            ft.Text(f"창단: {row['founded_year']}년", size=12, color=ft.Colors.GREY_700),
        ], spacing=3)

        card = ft.Container(
            content=ft.Row(
                [logo, info],
                spacing=12,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=14,
            border=ft.Border.all(1, ft.Colors.BLUE_100),
            border_radius=10,
            bgcolor=ft.Colors.WHITE,
            width=270,
            shadow=ft.BoxShadow(blur_radius=4, color=ft.Colors.GREY_200, offset=ft.Offset(1, 2)),
        )
        cards.append(card)

    # 5열 그리드 배치
    rows_ui = []
    for i in range(0, len(cards), 5):
        rows_ui.append(ft.Row(cards[i:i + 5], wrap=True, spacing=12))

    return ft.Column(
        [
            make_header(f"KBO 팀 목록 (총 {len(df)}개 구단)",
                        "각 팀 로고는 DB의 logo_url 컬럼에서 불러옵니다."),
            ft.Divider(height=1, color=ft.Colors.BLUE_100),
            ft.Column(rows_ui, spacing=12),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


# ============================================================
# UC-03/04: 선수 목록 화면 - 팀별 필터링 + 사진(photo_url) 출력
# ============================================================

def build_player_view(service: KBOService, page: ft.Page) -> ft.Column:
    """선수 목록 조회 및 팀별 필터링 화면 - 선수 사진 출력"""
    teams_df = service.get_teams()

    options = [ft.dropdown.Option(key="all", text="전체 팀")]
    for _, t in teams_df.iterrows():
        options.append(ft.dropdown.Option(key=str(int(t["team_id"])), text=t["name"]))

    # 선수 카드 컨테이너 (동적 갱신)
    cards_col = ft.Column([], spacing=8, scroll=ft.ScrollMode.AUTO)
    header_text = ft.Text("", size=13, color=ft.Colors.GREY_600)

    def build_player_cards(team_id=None):
        """선수 정보를 카드 형태로 빌드 - photo_url → ft.Image 출력"""
        df = service.get_players(team_id)
        header_text.value = f"선수 {len(df)}명"

        cards = []
        for _, row in df.iterrows():
            # DB photo_url → ft.Image로 선수 사진 출력
            photo = ft.Image(
                src=str(row["photo_url"]),
                width=50,
                height=50,
                fit=ft.BoxFit.COVER,
                border_radius=25,
                error_content=ft.Icon(ft.Icons.PERSON, size=36, color=ft.Colors.GREY_400),
            )
            detail = ft.Column([
                ft.Text(f"#{row['jersey_number']}  {row['player_name']}",
                        size=14, weight=ft.FontWeight.BOLD),
                ft.Text(f"{row['team_name']}  |  {row['position']}",
                        size=12, color=ft.Colors.GREY_600),
            ], spacing=2)

            card = ft.Container(
                content=ft.Row([photo, detail], spacing=12,
                               vertical_alignment=ft.CrossAxisAlignment.CENTER),
                padding=10,
                border=ft.Border.all(1, ft.Colors.GREY_200),
                border_radius=8,
                bgcolor=ft.Colors.WHITE,
            )
            cards.append(card)

        cards_col.controls = cards

    def on_team_change(e):
        val = e.control.value
        tid = None if val == "all" else int(val)
        build_player_cards(tid)
        page.update()

    dropdown = ft.Dropdown(
        label="팀 선택",
        options=options,
        value="all",
        width=220,
        on_select=on_team_change,
    )

    build_player_cards()  # 초기 전체 로드

    return ft.Column(
        [
            make_header("선수 목록", "player JOIN team 쿼리로 소속팀명 함께 조회"),
            ft.Row([ft.Text("팀 선택:", size=14), dropdown, header_text],
                   vertical_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
            ft.Divider(height=1, color=ft.Colors.BLUE_100),
            cards_col,
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


# ============================================================
# UC-05: 경기 결과 화면
# ============================================================

def build_game_view(service: KBOService) -> ft.Column:
    """경기 결과 조회 화면 - game JOIN team (홈/원정) + 승리팀 표시"""
    df = service.get_games()
    rows = [
        [row["game_id"], row["game_date"], row["home_team"],
         f"{row['home_score']} : {row['away_score']}", row["away_team"], row["winner"]]
        for _, row in df.iterrows()
    ]
    table = make_data_table(
        ["경기ID", "경기일", "홈팀", "스코어", "원정팀", "승리팀"], rows
    )
    return ft.Column(
        [
            make_header(f"경기 결과 (총 {len(df)}경기)",
                        "game JOIN team(홈팀) JOIN team(원정팀) - 최신순 정렬"),
            ft.Divider(height=1, color=ft.Colors.BLUE_100),
            table,
        ],
        spacing=12,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


# ============================================================
# UC-06: 통합 기록(Join 뷰) 화면 - 4개 테이블 LEFT JOIN
# ============================================================

def build_join_view(service: KBOService) -> ft.Column:
    """4개 테이블 LEFT JOIN 통합 기록 조회 화면"""
    df = service.get_join_stats()
    rows = [
        [row["player_name"], row["team_name"], row["game_date"],
         row["opponent_team"], row["at_bats"], row["hits"],
         row["home_runs"], row["rbi"]]
        for _, row in df.iterrows()
    ]
    table = make_data_table(
        ["선수명", "소속팀", "경기일", "상대팀", "타수", "안타", "홈런", "타점"], rows
    )

    sql_label = ft.Text(
        "player_game_stat  LEFT JOIN player  LEFT JOIN team  LEFT JOIN team(상대)",
        size=11,
        color=ft.Colors.GREY_500,
        italic=True,
    )

    return ft.Column(
        [
            make_header("선수별 경기 기록 통합 조회", "경기일 내림차순"),
            sql_label,
            ft.Divider(height=1, color=ft.Colors.BLUE_100),
            table,
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


# ============================================================
# UC-07: 팀별 타격 집계 통계 화면 (GROUP BY)
# ============================================================

def build_stats_view(service: KBOService) -> ft.Column:
    """팀별 타격 집계 통계 - GROUP BY, SUM, COUNT, ROUND, NULLIF"""
    df = service.get_team_batting_stats()
    rows = [
        [row["team_name"], int(row["player_count"]),
         int(row["total_at_bats"]), int(row["total_hits"]),
         f"{float(row['batting_avg']):.3f}",
         int(row["total_home_runs"]), int(row["total_rbi"])]
        for _, row in df.iterrows()
    ]
    table = make_data_table(
        ["팀명", "선수수", "타수", "안타", "타율", "홈런", "타점"], rows
    )

    sql_label = ft.Text(
        "team LEFT JOIN player LEFT JOIN player_game_stat  →  GROUP BY  |  SUM / COUNT / ROUND / NULLIF",
        size=11,
        color=ft.Colors.GREY_500,
        italic=True,
    )

    return ft.Column(
        [
            make_header("팀별 타격 집계 통계", "타율 내림차순"),
            sql_label,
            ft.Divider(height=1, color=ft.Colors.BLUE_100),
            table,
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


# ============================================================
# UC-08: 경기 기록 추가 화면 (INSERT)
# ============================================================

def build_add_stat_view(service: KBOService, page: ft.Page,
                        refresh_join: callable, refresh_stats: callable) -> ft.Column:
    """경기 기록 추가 화면 - INSERT INTO player_game_stat"""
    players_df = service.get_all_players_simple()
    games_df   = service.get_all_games_simple()

    player_opts = [
        ft.dropdown.Option(key=str(int(r["player_id"])),
                           text=f"{r['player_name']} ({r['team_name']})")
        for _, r in players_df.iterrows()
    ]
    game_opts = [
        ft.dropdown.Option(key=str(int(r["game_id"])), text=r["label"])
        for _, r in games_df.iterrows()
    ]

    dd_player  = ft.Dropdown(label="선수 선택", options=player_opts, width=320)
    dd_game    = ft.Dropdown(label="경기 선택", options=game_opts,   width=320)
    tf_atbats  = ft.TextField(label="타수",  width=120, value="4",
                              keyboard_type=ft.KeyboardType.NUMBER)
    tf_hits    = ft.TextField(label="안타",  width=120, value="0",
                              keyboard_type=ft.KeyboardType.NUMBER)
    tf_hr      = ft.TextField(label="홈런",  width=120, value="0",
                              keyboard_type=ft.KeyboardType.NUMBER)
    tf_rbi     = ft.TextField(label="타점",  width=120, value="0",
                              keyboard_type=ft.KeyboardType.NUMBER)
    result_text = ft.Text("", size=14, color=ft.Colors.GREEN_700)

    def on_submit(e):
        if not dd_player.value or not dd_game.value:
            result_text.value = "오류: 선수와 경기를 모두 선택해주세요."
            result_text.color = ft.Colors.RED_700
            page.update()
            return
        try:
            msg = service.add_stat(
                player_id=int(dd_player.value),
                game_id=int(dd_game.value),
                at_bats=int(tf_atbats.value or 0),
                hits=int(tf_hits.value or 0),
                home_runs=int(tf_hr.value or 0),
                rbi=int(tf_rbi.value or 0),
            )
            result_text.color = (ft.Colors.GREEN_700
                                 if "성공" in msg else ft.Colors.RED_700)
            result_text.value = msg
            # Join 뷰 및 통계 뷰 캐시 갱신
            refresh_join()
            refresh_stats()
        except ValueError:
            result_text.value = "오류: 숫자를 올바르게 입력하세요."
            result_text.color = ft.Colors.RED_700
        page.update()

    return ft.Column(
        [
            make_header("경기 기록 추가", "INSERT INTO player_game_stat"),
            ft.Divider(height=1, color=ft.Colors.BLUE_100),
            ft.Text("선수와 경기를 선택하고 타격 기록을 입력하세요.",
                    size=13, color=ft.Colors.GREY_700),
            ft.Container(height=8),
            dd_player,
            dd_game,
            ft.Container(height=4),
            ft.Row([tf_atbats, tf_hits, tf_hr, tf_rbi], spacing=12),
            ft.Container(height=8),
            ft.Button(
                "기록 추가",
                icon=ft.Icons.ADD_CIRCLE,
                on_click=on_submit,
                style=ft.ButtonStyle(bgcolor=ft.Colors.BLUE_700,
                                     color=ft.Colors.WHITE),
                width=160,
            ),
            result_text,
        ],
        spacing=10,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )


# ============================================================
# 메인 앱
# ============================================================

def main(page: ft.Page):
    page.title = "KBO 야구 경기 관리 시스템"
    page.window.width  = 1250
    page.window.height = 780
    page.theme_mode    = ft.ThemeMode.LIGHT
    page.padding       = 0
    page.bgcolor       = ft.Colors.GREY_100

    # DB 초기화 및 서비스 생성
    db      = DatabaseManager("kbo.db")
    service = KBOService(db)
    service.initialize()  # 테이블 생성 + 샘플 데이터 삽입

    # 콘텐츠 영역 참조
    content_ref = ft.Ref[ft.Container]()

    # 뷰 캐시 (탭별 최초 1회 빌드)
    view_cache: dict = {}

    def refresh_view(index: int):
        """특정 탭의 캐시를 삭제하여 다음 접근 시 재빌드"""
        view_cache.pop(index, None)

    def get_view(index: int) -> ft.Control:
        if index not in view_cache:
            if index == 0:
                view_cache[0] = build_team_view(service)
            elif index == 1:
                view_cache[1] = build_player_view(service, page)
            elif index == 2:
                view_cache[2] = build_game_view(service)
            elif index == 3:
                view_cache[3] = build_join_view(service)
            elif index == 4:
                view_cache[4] = build_stats_view(service)
            elif index == 5:
                # 기록 추가 후 Join 뷰(3)·통계 뷰(4) 캐시 무효화 후 재빌드
                view_cache[5] = build_add_stat_view(
                    service, page,
                    refresh_join=lambda: refresh_view(3),
                    refresh_stats=lambda: refresh_view(4),
                )
        return view_cache[index]

    def on_nav_change(e):
        idx = e.control.selected_index
        content_ref.current.content = ft.Container(
            content=get_view(idx),
            padding=ft.Padding.only(left=24, right=24, top=16, bottom=16),
            expand=True,
        )
        page.update()

    # 좌측 NavigationRail
    rail = ft.NavigationRail(
        selected_index=0,
        label_type=ft.NavigationRailLabelType.ALL,
        min_width=110,
        bgcolor=ft.Colors.BLUE_900,
        indicator_color=ft.Colors.BLUE_200,
        unselected_label_text_style=ft.TextStyle(color=ft.Colors.BLUE_100, size=11),
        selected_label_text_style=ft.TextStyle(color=ft.Colors.WHITE, size=11,
                                               weight=ft.FontWeight.BOLD),
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.GROUPS_OUTLINED,
                selected_icon=ft.Icons.GROUPS,
                label="팀",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.PERSON_OUTLINE,
                selected_icon=ft.Icons.PERSON,
                label="선수",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.SPORTS_BASEBALL_OUTLINED,
                selected_icon=ft.Icons.SPORTS_BASEBALL,
                label="경기",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.TABLE_VIEW_OUTLINED,
                selected_icon=ft.Icons.TABLE_VIEW,
                label="Join 뷰",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.BAR_CHART_OUTLINED,
                selected_icon=ft.Icons.BAR_CHART,
                label="통계",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.ADD_CIRCLE_OUTLINE,
                selected_icon=ft.Icons.ADD_CIRCLE,
                label="기록추가",
            ),
        ],
        on_change=on_nav_change,
    )

    # 상단 AppBar
    page.appbar = ft.AppBar(
        title=ft.Text(
            "⚾  KBO 야구 경기 관리 시스템",
            color=ft.Colors.WHITE,
            size=17,
            weight=ft.FontWeight.BOLD,
        ),
        bgcolor=ft.Colors.BLUE_800,
        center_title=False,
    )

    # 전체 레이아웃: 사이드바 | 콘텐츠
    page.add(
        ft.Row(
            [
                rail,
                ft.VerticalDivider(width=1, color=ft.Colors.GREY_300),
                ft.Container(
                    ref=content_ref,
                    content=ft.Container(
                        content=get_view(0),
                        padding=ft.Padding.only(left=24, right=24, top=16, bottom=16),
                        expand=True,
                    ),
                    expand=True,
                    bgcolor=ft.Colors.GREY_50,
                ),
            ],
            expand=True,
            spacing=0,
            vertical_alignment=ft.CrossAxisAlignment.START,
        )
    )


if __name__ == "__main__":
    # assets_dir 지정: DB의 "/images/..." 경로를 assets/images 폴더에서 로드
    ft.run(main, assets_dir="assets")
