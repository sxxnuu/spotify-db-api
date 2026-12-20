[인기차트 view]
Blueprint 방식으로 작성했고 API 3개(라우트 5개) 들어있습니다!

1. 인기차트 상단 정보·수록곡 수·신규 진입곡 수 조회 (GET)
2. 인기차트 수록곡·순위·순위 변동 조회 (GET)
3. 플레이리스트 저장(+ 버튼) 여부 조회·저장·저장 취소 (GET / POST / DELETE)
   차트·편집자·다른 사람의 공개 플레이리스트 모두 이 API로 저장
+ 수록곡 조회 API에 공동 아티스트 표시와 7일 전 차트 대비 순위 상승·하락·신규 진입 표시 기능 포함

GET    /api/charts/{playlist_id}?chart_date=2026-11-14
GET    /api/charts/{playlist_id}/tracks?chart_date=2026-11-14
GET    /api/playlists/{playlist_id}/follow?user_id=2
POST   /api/playlists/{playlist_id}/follow   Body: { "user_id": 2 }
DELETE /api/playlists/{playlist_id}/follow   Body: { "user_id": 2 }

미니 플레이어 (liked.py, PLAY_HISTORY)
GET    /api/now-playing?user_id=2
POST   /api/plays                            Body: { "user_id": 2, "track_id": 1 }

다운로드 (liked.py 의 공용 API, 차트는 가장 최근 주 곡)
GET    /api/downloads?user_id=2&playlist_id=1
POST   /api/downloads                        Body: { "user_id": 2, "playlist_id": 1 }
DELETE /api/downloads                        Body: { "user_id": 2, "playlist_id": 1 }
