[liked view - 좋아요 표시한 곡]
Blueprint 방식으로 작성했고 총 9개 API 들어있습니다!
코드의 16번째 줄 password만 본인 MYSQL 비밀번호로 변경해서 추가해주세용

1. 좋아요 표시한 곡 목록 조회 (GET)
2. 필터 칩 3개 조회 (GET)
3. 좋아요 추가 (POST)
4. 좋아요 취소 (DELETE)
5. 셔플 (GET)
6. 재생 (POST)
7. 미니 플레이어 조회 (GET)
8. 다운로드 버튼 상태·켜기 (GET·POST) — 차트·플레이리스트 공용
9. 다운로드 끄기 (DELETE)            — 차트·플레이리스트 공용
+ 목록 조회 API에 정렬 기준 변경(최근 추가됨·제목·아티스트·앨범)과 필터 칩 선택(태그별 곡만 보기) 기능 포함
+ 주소는 /api/users/{user_id}/... 형식이에요 (예: /api/users/2/liked)
+ 3·4 좋아요 추가·취소, 6·7 재생·미니 플레이어, 8·9 다운로드는 모든 화면 공용 API: /api/likes, /api/plays, /api/now-playing, /api/downloads

GET /api/users/{user_id}/liked
GET /api/users/{user_id}/liked/chips
POST /api/likes                  Body: { "user_id": 2, "track_id": 5 }
DELETE /api/likes                Body: { "user_id": 2, "track_id": 5 }
GET /api/users/{user_id}/liked/shuffle
POST /api/plays                  Body: { "user_id": 2, "track_id": 1 }
GET /api/now-playing?user_id=2
GET /api/downloads?user_id=2        (버튼 상태)
POST /api/downloads              Body: { "user_id": 2 }
DELETE /api/downloads            Body: { "user_id": 2 }
