[playlist view]
Blueprint 방식으로 작성했고 총 8개 API 들어있습니다!
코드의 16번째 줄 password만 본인 MYSQL 비밀번호로 변경해서 추가해주세용

1. 플레이리스트 정보 조회 (GET)
2. 수록곡 조회 (GET)
3. 플레이리스트에 음악 추가 (POST)
4. 플레이리스트에서 음악 삭제 (DELETE)
5. 플레이리스트 이름·설명·공개 여부 수정 (PATCH)
6. 플레이리스트 삭제 (DELETE)
7. 공동 작업자 조회 (GET)
8. 공동 작업자 초대 (POST)
+ 수록곡 조회 API에 **음악 검색(제목·아티스트·앨범)**과 **정렬 기준 변경(맞춤형 순서·제목·아티스트·앨범·최근 추가)** 기능 포함

GET /api/playlists/{playlist_id}
GET /api/playlists/{playlist_id}/tracks
POST /api/playlists/{playlist_id}/tracks
DELETE /api/playlists/{playlist_id}/tracks/{track_id}
PATCH /api/playlists/{playlist_id}
DELETE /api/playlists/{playlist_id}
GET /api/playlists/{playlist_id}/members
POST /api/playlists/{playlist_id}/members

+ 다운로드는 liked.py 의 공용 API
GET /api/downloads?user_id=2&playlist_id=4
POST /api/downloads     Body: { "user_id": 2, "playlist_id": 4 }
DELETE /api/downloads   Body: { "user_id": 2, "playlist_id": 4 }
