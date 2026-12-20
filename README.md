# Spotify-inspired Database & REST API

Spotify 모바일 앱의 4개 화면을 분석하여 설계한 **MySQL 데이터베이스 + Flask REST API** 팀 프로젝트입니다. 실제 Spotify 서비스 또는 공식 Spotify API와는 무관합니다. 프론트엔드 및 실제 음원 재생 기능은 구현하지 않았습니다.

## 주요 기능

- **차트**: 주간 순위, 지난주 대비 순위 변화, 플레이리스트 저장
- **아티스트**: 프로필, 인기곡/앨범, 팔로우, 관련 플레이리스트 및 유사 아티스트 추천
- **좋아요**: 곡 목록, 태그 필터, 정렬, 셔플, 좋아요/다운로드 상태
- **내 플레이리스트**: 상세 조회, 곡 검색·정렬·추가·삭제, 정보 수정·삭제, 공동 작업자 조회·초대
- **공통 API**: 최근 재생 기록 기반 미니 플레이어, 재생 이벤트 기록, 좋아요, 다운로드 상태 기록

총 **16개 테이블 / 24개 외래키 / 34개 REST API 메서드·경로 조합**을 구현했습니다.

## 기술 스택

- Python / Flask (Blueprint)
- MySQL 8.x
- PyMySQL, pandas
- Postman

## 디렉터리 구조

```text
.
├── spotify.py              # 통합 Flask 서버 진입점 (기본 포트 5001)
├── code/
│   ├── chart.py            # 차트 API (5)
│   ├── artist.py           # 아티스트 API (11)
│   ├── liked.py            # 공용 API (7) + 좋아요 전용 API (3)
│   └── playlist.py         # 내 플레이리스트 API (8)
├── schema.sql              # MySQL 데이터베이스/테이블 생성
├── seed.sql                # 테스트용 가상 데이터
├── Spotify_API.postman_collection.json
├── endpoint_tree.txt       # API 경로 안내
├── view_image/             # 화면 분석에 사용된 참고 이미지
├── readme/                 # 팀별 개별 기능 메모
├── docs/DB_Report.docx     # 최종 프로젝트 보고서
├── requirements.txt
└── .gitignore
```

## 로컬 실행 (Windows / PowerShell)

1. Python 3 및 MySQL 8.x를 설치하고 MySQL 서버를 실행합니다.
2. 프로젝트 루트 폴더에서 가상환경을 생성하고 패키지를 설치합니다.

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

3. MySQL Workbench에서 **`schema.sql`을 먼저**, 그다음 **`seed.sql`**을 실행합니다. `schema.sql`은 기존 프로젝트 테이블을 삭제 후 재생성하므로, 기존 데이터가 있으면 백업하세요.
4. MySQL 계정이 `root`가 아니면 PowerShell에서 실행 전에 `$env:MYSQL_USER = '계정명'`을 설정합니다. (호스트·포트·DB명도 `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_DATABASE`로 변경 가능)
5. 서버를 실행합니다.

```powershell
python spotify.py
```

6. 터미널에서 `MySQL 비밀번호:` 입력 프롬프트가 뜨면 **로컬 MySQL 비밀번호**를 입력합니다. 기본 서버 주소는 `http://127.0.0.1:5001`입니다.

### API 요청 예시

```text
GET http://127.0.0.1:5001/
GET http://127.0.0.1:5001/api/playlists/4?user_id=2
GET http://127.0.0.1:5001/api/playlists/4/tracks?user_id=2
GET http://127.0.0.1:5001/api/users/2/liked
GET http://127.0.0.1:5001/api/now-playing?user_id=2
```

요청 전체 목록은 `endpoint_tree.txt`와 `docs/DB_Report.docx`를 참고하세요. 이 과제는 로그인/토큰 인증 대신 요청의 `user_id`를 신뢰하는 교육용 구현이므로 실서비스에 그대로 배포하지 마세요.

## 담당 역할

- **팀 프로젝트**: 데이터베이스 모델링, 통합 API 설계 및 화면 분석을 팀 단위로 진행
- **내 담당 기능**: `code/playlist.py` — 플레이리스트 관련 8개 API, 검색·정렬 및 공동 작업자 기능

> 개인 포트폴리오로 공개하기 전에 팀원의 코드·보고서·이미지 공유 동의를 확인하고, README의 기여 설명을 실제 수행 범위에 맞게 수정하세요. 화면 캡처 등 제3자 저작물 공개 범위도 확인이 필요합니다.

## 한계 및 향후 개선

- 실제 음원 스트리밍, 실시간 재생상태 관리, 프론트엔드는 포함하지 않음
- 로그인/인증 및 일관된 JSON 응답 구조 개선 필요
- 추후 프론트엔드 연동, 테스트 자동화, 환경변수 관리 개선 가능
