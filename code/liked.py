import os
from flask import Flask, Blueprint, jsonify, request
import pymysql


# ============================================================
# 1. Blueprint / MySQL 연결
# ============================================================

liked_bp = Blueprint("liked", __name__)


def get_connection():
    return pymysql.connect(
        host=os.environ.get('MYSQL_HOST', 'localhost'),
        port=int(os.environ.get('MYSQL_PORT', '3306')),
        user=os.environ.get('MYSQL_USER', 'root'),
        password=os.environ.get('MYSQL_PASSWORD', ''),  # MYSQL_PASSWORD 환경변수: spotify.py 실행 시 입력
        database=os.environ.get('MYSQL_DATABASE', 'spotify'),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor
    )


# ============================================================
# 2. 공통 함수
# ============================================================

# 오류 응답
def error(message, status):
    return jsonify({"error": message}), status


# JSON Body 가져오기 (없거나 형식이 틀리면 None)
def get_body():
    value = request.get_json(silent=True)
    if isinstance(value, dict):
        return value
    return None


# 사용자 존재 여부 확인
def user_exists(cursor, user_id):
    cursor.execute(
        "SELECT 1 FROM USERS WHERE user_id = %s",
        (user_id,)
    )
    return cursor.fetchone() is not None


# 「곡 N개」 — 사용자가 좋아요한 곡 수
def count_liked(cursor, user_id):
    cursor.execute(
        "SELECT COUNT(*) AS cnt FROM SAVED_TRACK WHERE user_id = %s",
        (user_id,)
    )
    return cursor.fetchone()["cnt"]


# 다운로드 버튼 상태 — 좋아요한 곡이 전부 다운로드되어 있으면 True
# (저장하지 않고 SAVED_TRACK 과 DOWNLOADED_TRACK 을 비교해서 계산)
def is_all_downloaded(cursor, user_id):
    cursor.execute(
        """
        SELECT
            COUNT(*)          AS liked_count,
            COUNT(d.track_id) AS downloaded_count

        FROM SAVED_TRACK s

        LEFT JOIN DOWNLOADED_TRACK d
            ON d.user_id  = s.user_id
           AND d.track_id = s.track_id

        WHERE s.user_id = %s
        """,
        (user_id,)
    )
    row = cursor.fetchone()
    return row["liked_count"] > 0 and row["liked_count"] == row["downloaded_count"]


# 좋아요한 곡 목록 — API 1(목록)과 API 5(셔플)가 같이 쓴다
# - display_title : 제목 + 「(Feat. 아이유)」 (role = 'feat' 아티스트)
# - artists       : 「Crush 및 아이유」 (credit_order 순)
# order_sql 은 함수 안에서 정해진 값만 넘긴다 (사용자 입력을 그대로 넣지 않음)
def fetch_liked_tracks(cursor, user_id, order_sql, tag_id=None):

    where = "WHERE s.user_id = %s"
    params = [user_id]

    # 필터 칩을 눌렀을 때: 그 태그가 붙은 곡만
    if tag_id is not None:
        where += """
            AND t.track_id IN (
                SELECT track_id
                FROM TRACK_TAG
                WHERE tag_id = %s
            )
        """
        params.append(tag_id)

    sql = f"""
        SELECT
            t.track_id,

            CONCAT(
                t.title,
                IFNULL(
                    CONCAT(
                        ' (Feat. ',
                        GROUP_CONCAT(
                            CASE WHEN ta.role = 'feat' THEN a.name END
                            ORDER BY ta.credit_order
                            SEPARATOR ', '
                        ),
                        ')'
                    ),
                    ''
                )
            ) AS display_title,

            GROUP_CONCAT(
                a.name
                ORDER BY ta.credit_order
                SEPARATOR ' 및 '
            ) AS artists,

            al.title AS album_title,
            al.cover_url,
            t.is_explicit,
            t.video_url,
            s.saved_at

        FROM SAVED_TRACK s

        JOIN TRACK t
            ON t.track_id = s.track_id

        JOIN ALBUM al
            ON al.album_id = t.album_id

        JOIN TRACK_ARTIST ta
            ON ta.track_id = t.track_id

        JOIN ARTIST a
            ON a.artist_id = ta.artist_id

        {where}

        GROUP BY
            t.track_id,
            t.title,
            t.track_no,
            al.title,
            al.cover_url,
            t.is_explicit,
            t.video_url,
            s.saved_at

        ORDER BY {order_sql}
    """

    cursor.execute(sql, tuple(params))
    tracks = cursor.fetchall()

    # JSON으로 보내기 좋게 변환
    for track in tracks:
        track["is_explicit"] = bool(track["is_explicit"])
        track["has_video"] = track["video_url"] is not None
        track["saved_at"] = track["saved_at"].isoformat()

    return tracks


# 미니 플레이어 — 사용자의 가장 최근 재생 1곡 (없으면 None)
def fetch_now_playing(cursor, user_id):
    cursor.execute(
        """
        SELECT
            ph.play_id,
            t.track_id,
            t.title,

            (
                SELECT GROUP_CONCAT(
                    ar.name
                    ORDER BY ta.credit_order
                    SEPARATOR ' 및 '
                )
                FROM TRACK_ARTIST ta
                JOIN ARTIST ar
                    ON ar.artist_id = ta.artist_id
                WHERE ta.track_id = t.track_id
            ) AS artists,

            al.cover_url,
            ph.played_at,
            ph.ms_played,
            t.duration_ms,

            EXISTS (
                SELECT 1
                FROM SAVED_TRACK s
                WHERE s.user_id  = ph.user_id
                  AND s.track_id = ph.track_id
            ) AS is_saved

        FROM PLAY_HISTORY ph

        JOIN TRACK t
            ON t.track_id = ph.track_id

        JOIN ALBUM al
            ON al.album_id = t.album_id

        WHERE ph.user_id = %s

        ORDER BY ph.played_at DESC, ph.play_id DESC

        LIMIT 1
        """,
        (user_id,)
    )

    row = cursor.fetchone()

    if row is None:
        return None

    row["is_saved"] = bool(row["is_saved"])                 # ✅ 이면 True, ⊕ 이면 False
    row["played_at"] = row["played_at"].isoformat()
    row["progress_percent"] = round(                        # 진행 바
        min(row["ms_played"], row["duration_ms"]) * 100 / row["duration_ms"]
    )

    return row


# ============================================================
# API 1. 좋아요 표시한 곡 목록 조회 + 정렬 + 필터 칩
#
# GET /api/users/2/liked
#
# 화면 요소: 「곡 18개」, 다운로드 버튼 옆 작은 커버, 다운로드 버튼 상태,
#           곡 목록(썸네일·제목·Feat.·아티스트), 정렬하기, 필터 칩 선택
#
# 정렬 (정렬하기 메뉴):
# ?sort=recent  → 최근 추가됨 (기본값)
# ?sort=title   → 제목
# ?sort=artist  → 아티스트
# ?sort=album   → 앨범
#
# 필터 칩을 눌렀을 때:
# ?tag_id=1     → 케이팝 곡만
#
# 함께 사용 가능: ?tag_id=1&sort=title
# ============================================================

@liked_bp.route(
    "/api/users/<int:user_id>/liked",
    methods=["GET"]
)
def get_liked_tracks(user_id):

    # 정렬 기준 가져오기
    sort = request.args.get("sort", "recent").lower()

    # 필터 칩(태그) 가져오기 — 없으면 None
    tag_id = request.args.get("tag_id", type=int)

    # 정렬 기준별 SQL (정해진 값만 쓰도록 사전으로 고정)
    sort_map = {
        "recent": "s.saved_at DESC",
        "title": "t.title ASC",
        "artist": "artists ASC, t.title ASC",
        "album": "al.title ASC, t.track_no ASC"
    }

    if sort not in sort_map:
        return error(
            "sort는 recent, title, artist, album 중 하나여야 합니다.",
            400
        )

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            # 다운로드 버튼 옆 작은 커버 — 가장 최근에 좋아요한 곡의 앨범 커버
            cursor.execute(
                """
                SELECT al.cover_url
                FROM SAVED_TRACK s
                JOIN TRACK t  ON t.track_id  = s.track_id
                JOIN ALBUM al ON al.album_id = t.album_id
                WHERE s.user_id = %s
                ORDER BY s.saved_at DESC
                LIMIT 1
                """,
                (user_id,)
            )
            row = cursor.fetchone()
            header_cover = row["cover_url"] if row else None

            tracks = fetch_liked_tracks(
                cursor, user_id, sort_map[sort], tag_id
            )

            return jsonify({
                "user_id": user_id,
                "track_count": count_liked(cursor, user_id),   # 「곡 18개」 (필터와 무관)
                "header_cover": header_cover,
                "is_downloaded": is_all_downloaded(cursor, user_id),
                "sort": sort,
                "tag_id": tag_id,
                "result_count": len(tracks),
                "tracks": tracks
            }), 200

    finally:
        conn.close()


# ============================================================
# API 2. 필터 칩 3개 조회
#
# GET /api/users/2/liked/chips
#
# 화면 요소: 케이팝 · 활기찬 · 업비트 칩
# 좋아요한 곡들에 붙은 태그를 많은 순으로 3개
# 칩을 누르면 → API 1에 ?tag_id= 로 그 칩의 tag_id를 보낸다
# ============================================================

@liked_bp.route(
    "/api/users/<int:user_id>/liked/chips",
    methods=["GET"]
)
def get_liked_chips(user_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            cursor.execute(
                """
                SELECT
                    tg.tag_id,
                    tg.name,
                    COUNT(*) AS track_count

                FROM SAVED_TRACK s

                JOIN TRACK_TAG tt
                    ON tt.track_id = s.track_id

                JOIN TAG tg
                    ON tg.tag_id = tt.tag_id

                WHERE s.user_id = %s

                GROUP BY tg.tag_id, tg.name

                ORDER BY track_count DESC, tg.tag_id ASC

                LIMIT 3
                """,
                (user_id,)
            )

            chips = cursor.fetchall()

            return jsonify({
                "user_id": user_id,
                "chips": chips
            }), 200

    finally:
        conn.close()


# ============================================================
# API 3. 좋아요 추가
#
# POST /api/likes
#
# 화면 요소: 「곡 추가 ＋」, 미니 플레이어의 ⊕ 버튼 (모든 화면)
#
# Body:
# {
#     "user_id": 2,
#     "track_id": 5
# }
# ============================================================

@liked_bp.route(
    "/api/likes",
    methods=["POST"]
)
def add_liked_track():

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = data.get("user_id")

    if type(user_id) is not int or user_id <= 0:
        return error("올바른 user_id가 필요합니다.", 400)

    track_id = data.get("track_id")

    if type(track_id) is not int or track_id <= 0:
        return error("올바른 track_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            # 추가할 곡 존재 여부 확인
            cursor.execute(
                """
                SELECT track_id, title
                FROM TRACK
                WHERE track_id = %s
                """,
                (track_id,)
            )

            track = cursor.fetchone()

            if track is None:
                return error("존재하지 않는 곡입니다.", 404)

            # 이미 좋아요한 곡인지 확인
            # (PK (user_id, track_id) 덕분에 DB도 중복을 막아준다)
            cursor.execute(
                """
                SELECT 1
                FROM SAVED_TRACK
                WHERE user_id = %s
                  AND track_id = %s
                """,
                (user_id, track_id)
            )

            if cursor.fetchone():
                return error("이미 좋아요 표시한 곡입니다.", 409)

            # 좋아요 추가 (saved_at 은 기본값 = 지금 시각)
            cursor.execute(
                """
                INSERT INTO SAVED_TRACK (user_id, track_id)
                VALUES (%s, %s)
                """,
                (user_id, track_id)
            )

            conn.commit()

            return jsonify({
                "message": "좋아요 표시한 곡에 추가되었습니다.",
                "user_id": user_id,
                "track_id": track_id,
                "title": track["title"],
                "track_count": count_liked(cursor, user_id)    # 바뀐 「곡 N개」
            }), 201

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 4. 좋아요 취소
#
# DELETE /api/likes
#
# 화면 요소: 곡 옆 ⋯ 메뉴의 「좋아요 표시한 곡에서 삭제」,
#           미니 플레이어의 ✅ 버튼 (모든 화면)
#
# Body:
# {
#     "user_id": 2,
#     "track_id": 5
# }
# 원본 TRACK 데이터는 삭제되지 않음
# ============================================================

@liked_bp.route(
    "/api/likes",
    methods=["DELETE"]
)
def delete_liked_track():

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = data.get("user_id")
    track_id = data.get("track_id")

    if type(user_id) is not int or user_id <= 0:
        return error("올바른 user_id가 필요합니다.", 400)

    if type(track_id) is not int or track_id <= 0:
        return error("올바른 track_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            cursor.execute(
                """
                DELETE FROM SAVED_TRACK
                WHERE user_id = %s
                  AND track_id = %s
                """,
                (user_id, track_id)
            )

            if cursor.rowcount == 0:
                return error("좋아요 표시한 곡에 해당 곡이 없습니다.", 404)

            conn.commit()

            return jsonify({
                "message": "좋아요 표시한 곡에서 삭제되었습니다.",
                "user_id": user_id,
                "track_id": track_id,
                "track_count": count_liked(cursor, user_id)    # 바뀐 「곡 N개」
            }), 200

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 5. 셔플
#
# GET /api/users/2/liked/shuffle
#
# 화면 요소: 셔플 🔀 버튼
# 좋아요한 곡을 무작위 순서로 돌려준다 (부를 때마다 순서가 바뀜)
# 필터 칩을 고른 상태라면 ?tag_id=1 도 함께 쓸 수 있다
# ============================================================

@liked_bp.route(
    "/api/users/<int:user_id>/liked/shuffle",
    methods=["GET"]
)
def shuffle_liked_tracks(user_id):

    tag_id = request.args.get("tag_id", type=int)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            tracks = fetch_liked_tracks(
                cursor, user_id, "RAND()", tag_id
            )

            return jsonify({
                "user_id": user_id,
                "tag_id": tag_id,
                "result_count": len(tracks),
                "queue": tracks
            }), 200

    finally:
        conn.close()


# ============================================================
# API 6. 재생
#
# POST /api/plays
#
# 화면 요소: 초록 재생 ▶ 버튼, 곡을 눌러서 재생
# 재생할 때마다 PLAY_HISTORY 에 한 줄 추가 → 미니 플레이어가 그 곡으로 바뀐다
#
# Body:
# { "user_id": 2, "track_id": 24 }   → 그 곡 재생
# { "user_id": 2 }                   → ▶ 버튼: 좋아요 목록의 첫 곡(최근 추가) 재생
# ============================================================

@liked_bp.route(
    "/api/plays",
    methods=["POST"]
)
def play_track():

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요. (예: { \"user_id\": 2 })", 400)

    user_id = data.get("user_id")

    if type(user_id) is not int or user_id <= 0:
        return error("올바른 user_id가 필요합니다.", 400)

    track_id = data.get("track_id")

    if track_id is not None and (type(track_id) is not int or track_id <= 0):
        return error("올바른 track_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            # track_id 가 없으면 좋아요 목록 첫 곡
            if track_id is None:
                cursor.execute(
                    """
                    SELECT track_id
                    FROM SAVED_TRACK
                    WHERE user_id = %s
                    ORDER BY saved_at DESC
                    LIMIT 1
                    """,
                    (user_id,)
                )
                row = cursor.fetchone()

                if row is None:
                    return error("좋아요 표시한 곡이 없습니다.", 404)

                track_id = row["track_id"]

            else:
                cursor.execute(
                    "SELECT 1 FROM TRACK WHERE track_id = %s",
                    (track_id,)
                )
                if cursor.fetchone() is None:
                    return error("존재하지 않는 곡입니다.", 404)

            # 재생 기록 추가 (방금 시작했으니 들은 길이는 0)
            cursor.execute(
                """
                INSERT INTO PLAY_HISTORY
                    (user_id, track_id, played_at, ms_played)
                VALUES (%s, %s, NOW(), 0)
                """,
                (user_id, track_id)
            )

            conn.commit()

            return jsonify({
                "message": "재생을 시작했습니다.",
                "now_playing": fetch_now_playing(cursor, user_id)
            }), 201

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 7. 미니 플레이어 (모든 화면 하단)
#
# GET /api/now-playing?user_id=2
#
# 화면 요소: 미니 플레이어의 커버·곡명·아티스트, ⊕ / ✅ 표시, 진행 바
# - is_saved         : True 면 ✅, False 면 ⊕
# - progress_percent : 진행 바 (ms_played / duration_ms)
# ============================================================

@liked_bp.route(
    "/api/now-playing",
    methods=["GET"]
)
def get_now_playing():

    user_id = request.args.get("user_id", type=int)

    if user_id is None or user_id <= 0:
        return error("올바른 user_id가 필요합니다. (?user_id=2)", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            return jsonify({
                "user_id": user_id,
                "now_playing": fetch_now_playing(cursor, user_id)  # 재생 기록이 없으면 null
            }), 200

    finally:
        conn.close()


# ============================================================
# API 8·9. 다운로드 버튼 상태 · 켜기 · 끄기 (차트·플레이리스트·좋아요 공용)
#
# GET    /api/downloads?user_id=2&playlist_id=4   → 다운로드 버튼 상태
# POST   /api/downloads   Body: { "user_id": 2, "playlist_id": 4 }   → 켜기
# DELETE /api/downloads   Body: { "user_id": 2, "playlist_id": 4 }   → 끄기
#
# 대상 곡
#   playlist_id 없음          → 좋아요 표시한 곡 (SAVED_TRACK)
#   차트 (kind = 'chart')     → 가장 최근 주 차트 곡 (CHART_ENTRY)
#   그 외 플레이리스트         → 수록곡 (PLAYLIST_TRACK)
# 다운로드 기록은 DOWNLOADED_TRACK (user_id, track_id) 에 곡 단위로 저장
# ============================================================

# 화면별 대상 곡 목록 (SELECT track_id ...) 과 그 파라미터
SOURCE_LIKED = "SELECT track_id FROM SAVED_TRACK WHERE user_id = %s"

SOURCE_CHART = """
    SELECT track_id FROM CHART_ENTRY
    WHERE playlist_id = %s
      AND chart_date = (SELECT MAX(chart_date) FROM CHART_ENTRY WHERE playlist_id = %s)
"""

SOURCE_PLAYLIST = "SELECT track_id FROM PLAYLIST_TRACK WHERE playlist_id = %s"


def is_positive_int(value):
    return type(value) is int and value > 0


def download_inputs():
    # GET 은 쿼리, POST·DELETE 는 Body
    if request.method == "GET":
        user_id = request.args.get("user_id", type=int)
        playlist_id = request.args.get("playlist_id", type=int)
        if "playlist_id" in request.args and playlist_id is None:
            playlist_id = 0
    else:
        data = get_body()
        if data is None:
            return None, None, error("JSON 데이터를 입력하세요. (예: { \"user_id\": 2 })", 400)
        user_id = data.get("user_id")
        playlist_id = data.get("playlist_id")

    if not is_positive_int(user_id):
        return None, None, error("올바른 user_id가 필요합니다.", 400)

    if playlist_id is not None and not is_positive_int(playlist_id):
        return None, None, error("올바른 playlist_id가 필요합니다.", 400)

    return user_id, playlist_id, None


def download_source(cursor, user_id, playlist_id):
    # 대상 곡 목록을 고르고, 볼 수 없는 플레이리스트면 오류
    # 반환: (source 이름, SELECT 문, 파라미터, 오류 응답)
    if playlist_id is None:
        return "liked", SOURCE_LIKED, (user_id,), None

    cursor.execute(
        """
        SELECT
            p.kind,
            (p.is_public = TRUE OR p.owner_id = %s OR EXISTS (
                SELECT 1 FROM PLAYLIST_MEMBER m
                WHERE m.playlist_id = p.playlist_id AND m.user_id = %s
            )) AS can_view
        FROM PLAYLIST p
        WHERE p.playlist_id = %s
        """,
        (user_id, user_id, playlist_id)
    )
    playlist = cursor.fetchone()

    if playlist is None:
        return None, None, None, error("플레이리스트가 없습니다.", 404)

    if not playlist["can_view"]:
        return None, None, None, error("비공개 플레이리스트입니다.", 403)

    if playlist["kind"] == "chart":
        return "chart", SOURCE_CHART, (playlist_id, playlist_id), None

    return "playlist", SOURCE_PLAYLIST, (playlist_id,), None


def download_state(cursor, user_id, source_sql, source_params):
    # 대상 곡 수와 그중 다운로드한 곡 수
    cursor.execute(
        f"""
        SELECT
            COUNT(*)          AS track_count,
            COUNT(d.track_id) AS downloaded_count

        FROM ({source_sql}) s

        LEFT JOIN DOWNLOADED_TRACK d
            ON d.user_id  = %s
           AND d.track_id = s.track_id
        """,
        source_params + (user_id,)
    )
    row = cursor.fetchone()
    track_count = int(row["track_count"])
    downloaded_count = int(row["downloaded_count"])
    return {
        "track_count": track_count,
        "downloaded_count": downloaded_count,
        "is_downloaded": track_count > 0 and track_count == downloaded_count
    }


@liked_bp.route("/api/downloads", methods=["GET", "POST", "DELETE"])
def downloads():

    user_id, playlist_id, bad = download_inputs()
    if bad:
        return bad

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            if not user_exists(cursor, user_id):
                return error("사용자가 없습니다.", 404)

            source, source_sql, source_params, bad = download_source(
                cursor, user_id, playlist_id
            )
            if bad:
                return bad

            result = {
                "user_id": user_id,
                "playlist_id": playlist_id,
                "source": source
            }
            status = 200

            if request.method == "POST":
                cursor.execute(
                    f"""
                    INSERT INTO DOWNLOADED_TRACK (user_id, track_id)
                    SELECT %s, s.track_id
                    FROM ({source_sql}) s
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM DOWNLOADED_TRACK d
                        WHERE d.user_id  = %s
                          AND d.track_id = s.track_id
                    )
                    """,
                    (user_id,) + source_params + (user_id,)
                )
                result["message"] = "다운로드했습니다."
                result["added_count"] = cursor.rowcount
                conn.commit()
                status = 201

            elif request.method == "DELETE":
                cursor.execute(
                    f"""
                    DELETE d
                    FROM DOWNLOADED_TRACK d
                    JOIN ({source_sql}) s
                        ON s.track_id = d.track_id
                    WHERE d.user_id = %s
                    """,
                    source_params + (user_id,)
                )
                result["message"] = "다운로드를 해제했습니다."
                result["removed_count"] = cursor.rowcount
                conn.commit()

            result.update(download_state(cursor, user_id, source_sql, source_params))
            return jsonify(result), status

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# 3. Flask 서버 실행
#
# 단독 실행:
# python liked.py
#
# 팀 통합:
# spotify.py에서 liked_bp 등록
# ============================================================

if __name__ == "__main__":
    app = Flask(__name__)
    app.json.ensure_ascii = False   # 한글이 \uXXXX로 깨지지 않게
    app.register_blueprint(liked_bp)
    app.run(debug=True, port=5000)
