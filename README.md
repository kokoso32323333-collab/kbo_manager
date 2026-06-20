# KBO 야구 경기 관리 시스템
데이터베이스 Term Project 최종 결과 보고서 — 2025112071 서호경

> 본 폴더는 **최종 보고서 양식(2026-06-03)** 에 맞춰 전면 재구성한 버전(v2)입니다.

## 제출 파일 구성

| 파일 | 설명 |
|---|---|
| `KBO_최종보고서_2025112071_서호경.docx` | ✅ **LMS 제출 보고서** (양식 0~7장 + 참고문헌, 전체 소스코드 포함) |
| `main.py` | Flet GUI (6탭: 팀/선수/경기/Join/통계/기록추가, Flet 0.85 API) |
| `database.py` | DuckDB 연결 관리 (IDatabaseManager ABC) |
| `repository.py` | Repository 계층 (ABC 인터페이스 + DuckDB 구현체) |
| `service.py` | 비즈니스 로직, 샘플 데이터, 유효성 검사 |
| `requirements.txt` | flet>=0.85.0, duckdb>=1.0.0, pandas>=2.0.0 |
| `.gitignore` | DB 파일·캐시 제외 |
| `assets/images/` | 팀 로고·선수 사진 이미지 30개 (DB에 경로 저장, ft.Image로 출력) |
| `make_report.js` | 보고서 생성 스크립트(제출 불필요, 소스를 직접 읽어 보고서에 임베드) |

## 실행 방법

```bash
pip install -r requirements.txt
python main.py        # kbo.db는 최초 실행 시 자동 생성
```

> ⚠️ Flet 0.85+ 신 API(`ft.Colors`, `ft.Icons`, `ft.BoxFit`, `ft.Button`,
> `Dropdown.on_select`, `ft.run`)를 사용합니다. 반드시 `requirements.txt`로 설치하세요.

## 보고서 제출 전 직접 채워야 할 항목 (보고서 내 빨간 글씨 안내 위치)

양식 규정상 **빨간색 안내문은 제출 시 모두 삭제**해야 합니다. 아래 항목을 채운 뒤 빨간 글씨를 지우세요.

1. **0장 결과 요약** — (1)~(5) 각 증빙 캡처: ① DuckDB SQL/COUNT 결과, ② Join 뷰 화면, ③ 실행 화면, ④ image 저장 SQL + 출력 화면, ⑤ GitHub URL(text) + 저장소 화면
2. **2.1 전체 구성도** — 계층 구조 다이어그램 그림
3. **3.2 UI Design** — 6개 화면 와이어프레임(설계 그림, 캡처 아님)
4. **3.3 Conceptual Design** — Crow's Foot ERD 그림 (스키마는 보고서에 명시됨)
5. **3.5 Sequence Diagram** — (선택) 시퀀스 다이어그램 그림
6. **4.1~4.7** — 각 Use Case 실행 화면 캡처

## GitHub 업로드

```bash
git init
git add main.py database.py repository.py service.py requirements.txt README.md .gitignore assets
git commit -m "KBO 야구 경기 관리 시스템 - 데이터베이스 Term Project"
git remote add origin https://github.com/[본인계정]/kbo_manager.git
git push -u origin main
```

## 테이블 구조 (4개, BCNF)

| 테이블 | 레코드 | 설명 |
|---|---|---|
| `team` | 10 | KBO 10개 구단 (logo_url: 로고 이미지 경로 저장) |
| `player` | 20 | 선수 정보 (photo_url: 사진 이미지 경로 저장) |
| `game` | 15 | 경기 결과 (홈/원정 FK 2개, CHECK 제약) |
| `player_game_stat` | 25 | 선수별 경기 기록 — 관계 테이블 (M:N 분해) |
