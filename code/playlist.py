import os
from flask import Flask, Blueprint, jsonify, request
import pymysql


# ============================================================
# 1. Blueprint / MySQL 연결
# ============================================================

playlist_bp = Blueprint("playlist", __name__)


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

# 플레이리스트 존재 여부 확인
def find_playlist(cursor, playlist_id, lock=False):

    sql = """
        SELECT playlist_id, owner_id, kind, is_public
        FROM PLAYLIST
        WHERE playlist_id = %s
    """

    if lock:
        sql += " FOR UPDATE"

    cursor.execute(sql, (playlist_id,))
    return cursor.fetchone()


# 플레이리스트 수정 권한 확인
def can_edit(cursor, playlist_id, user_id, owner_id):

    if user_id == owner_id:
        return True

    cursor.execute(
        """
        SELECT 1
        FROM PLAYLIST_MEMBER
        WHERE playlist_id = %s
          AND user_id = %s
        """,
        (playlist_id, user_id)
    )

    return cursor.fetchone() is not None


# JSON Body 가져오기
def get_body():

    value = request.get_json(silent=True)

    if isinstance(value, dict):
        return value

    return None


# user_id 가져오기
def get_user_id(data):

    value = data.get("user_id")

    if type(value) is int and value > 0:
        return value

    return None


# 비공개 플레이리스트 조회 권한 확인
def check_view_permission(cursor, playlist, playlist_id):

    if playlist["is_public"]:
        return True

    viewer_id = request.args.get("user_id", type=int)

    if viewer_id is None:
        return False

    return can_edit(
        cursor,
        playlist_id,
        viewer_id,
        playlist["owner_id"]
    )


# 오류 응답
def error(message, status):
    return jsonify({"error": message}), status


# ============================================================
# API 1. 플레이리스트 기본 정보 조회
#
# GET /api/playlists/4
#
# 플레이리스트 제목, 설명, 소유자,
# 곡 수, 전체 재생 시간, 커버 이미지 조회
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>",
    methods=["GET"]
)
def get_playlist(playlist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(cursor, playlist_id)

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if not check_view_permission(
                cursor, playlist, playlist_id
            ):
                return error("조회 권한이 없습니다.", 403)

            sql = """
                SELECT
                    p.playlist_id,
                    p.title,
                    p.description,
                    p.kind,
                    p.is_public,
                    p.cover_url,
                    p.created_at,
                    p.owner_id,

                    u.display_name AS owner,

                    COUNT(pt.track_id) AS track_count,

                    COALESCE(
                        SUM(t.duration_ms), 0
                    ) AS total_duration_ms

                FROM PLAYLIST p

                JOIN USERS u
                    ON p.owner_id = u.user_id

                LEFT JOIN PLAYLIST_TRACK pt
                    ON p.playlist_id = pt.playlist_id

                LEFT JOIN TRACK t
                    ON pt.track_id = t.track_id

                WHERE p.playlist_id = %s

                GROUP BY
                    p.playlist_id,
                    p.title,
                    p.description,
                    p.kind,
                    p.is_public,
                    p.cover_url,
                    p.created_at,
                    p.owner_id,
                    u.display_name
            """

            cursor.execute(sql, (playlist_id,))
            result = cursor.fetchone()

            total_ms = int(result["total_duration_ms"])

            result["total_duration_ms"] = total_ms
            result["total_duration_minutes"] = total_ms // 60000

            result["created_at"] = (
                result["created_at"].isoformat()
            )

            # 앞 4곡의 앨범 커버 이미지 조회
            cursor.execute(
                """
                SELECT a.cover_url

                FROM PLAYLIST_TRACK pt

                JOIN TRACK t
                    ON pt.track_id = t.track_id

                JOIN ALBUM a
                    ON t.album_id = a.album_id

                WHERE pt.playlist_id = %s

                ORDER BY pt.position
                LIMIT 4
                """,
                (playlist_id,)
            )

            covers = cursor.fetchall()

            result["cover_images"] = [
                row["cover_url"] for row in covers
            ]

            return jsonify(result), 200

    finally:
        conn.close()


# ============================================================
# API 2. 플레이리스트 수록곡 조회 + 음악 검색 + 정렬
#
# GET /api/playlists/4/tracks
#
# 검색:
# ?q=MEOW
#
# 정렬:
# ?sort=custom  → 맞춤형 순서
# ?sort=title   → 제목순
# ?sort=artist  → 아티스트순
# ?sort=album   → 앨범순
# ?sort=recent  → 최근 추가순
#
# 검색과 정렬 동시 사용 가능
# ?q=MEOVV&sort=title
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>/tracks",
    methods=["GET"]
)
def get_playlist_tracks(playlist_id):

    # 검색어 가져오기
    keyword = request.args.get("q", "").strip()

    # 정렬 기준 가져오기
    sort = request.args.get("sort", "custom").lower()

    # 정렬 기준별 SQL
    sort_map = {
        "custom": "pt.position ASC",
        "title": "t.title ASC, pt.position ASC",
        "artist": "artists ASC, pt.position ASC",
        "album": "a.title ASC, pt.position ASC",
        "recent": "pt.added_at DESC, pt.position DESC"
    }

    # 잘못된 정렬 기준 확인
    if sort not in sort_map:
        return error(
            "sort는 custom, title, artist, album, recent 중 하나여야 합니다.",
            400
        )

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(cursor, playlist_id)

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if not check_view_permission(
                cursor, playlist, playlist_id
            ):
                return error("조회 권한이 없습니다.", 403)

            # 기본 조건
            where = "WHERE pt.playlist_id = %s"
            params = [playlist_id]

            # 음악 검색 기능
            # 곡 제목, 아티스트, 앨범 제목 검색
            if keyword:

                where += """
                    AND (
                        t.title LIKE %s

                        OR a.title LIKE %s

                        OR EXISTS (
                            SELECT 1

                            FROM TRACK_ARTIST ta2

                            JOIN ARTIST ar2
                                ON ar2.artist_id = ta2.artist_id

                            WHERE ta2.track_id = t.track_id
                              AND ar2.name LIKE %s
                        )
                    )
                """

                pattern = f"%{keyword}%"

                params.extend([
                    pattern,
                    pattern,
                    pattern
                ])

            # 음악 목록 조회
            sql = f"""
                SELECT
                    pt.playlist_id,
                    pt.position,

                    t.track_id,
                    t.title,
                    t.duration_ms,
                    t.is_explicit,
                    t.video_url,

                    a.album_id,
                    a.title AS album_title,
                    a.cover_url,

                    (
                        SELECT GROUP_CONCAT(
                            ar.name
                            ORDER BY ta.credit_order
                            SEPARATOR ', '
                        )

                        FROM TRACK_ARTIST ta

                        JOIN ARTIST ar
                            ON ar.artist_id = ta.artist_id

                        WHERE ta.track_id = t.track_id

                    ) AS artists,

                    pt.added_by,
                    pt.added_at

                FROM PLAYLIST_TRACK pt

                JOIN TRACK t
                    ON t.track_id = pt.track_id

                JOIN ALBUM a
                    ON a.album_id = t.album_id

                {where}

                ORDER BY {sort_map[sort]}
            """

            cursor.execute(sql, tuple(params))

            tracks = cursor.fetchall()

            # 날짜를 JSON으로 변환
            for track in tracks:
                track["added_at"] = (
                    track["added_at"].isoformat()
                )

            return jsonify({
                "playlist_id": playlist_id,
                "track_count": len(tracks),
                "search_query": keyword,
                "sort": sort,
                "tracks": tracks
            }), 200

    finally:
        conn.close()


# ============================================================
# API 3. 플레이리스트에 음악 추가
#
# POST /api/playlists/4/tracks
#
# Body:
# {
#     "user_id": 2,
#     "track_id": 2
# }
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>/tracks",
    methods=["POST"]
)
def add_playlist_track(playlist_id):

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = get_user_id(data)
    track_id = data.get("track_id")

    if user_id is None:
        return error("올바른 user_id가 필요합니다.", 400)

    if type(track_id) is not int or track_id <= 0:
        return error("올바른 track_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(
                cursor, playlist_id, lock=True
            )

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if playlist["kind"] != "user":
                return error(
                    "사용자 플레이리스트만 수정할 수 있습니다.",
                    403
                )

            if not can_edit(
                cursor,
                playlist_id,
                user_id,
                playlist["owner_id"]
            ):
                return error("음악 추가 권한이 없습니다.", 403)

            # 추가할 음악 존재 여부 확인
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
                return error("존재하지 않는 음악입니다.", 404)

            # 중복 음악 확인
            cursor.execute(
                """
                SELECT 1
                FROM PLAYLIST_TRACK
                WHERE playlist_id = %s
                  AND track_id = %s
                """,
                (playlist_id, track_id)
            )

            if cursor.fetchone():
                return error(
                    "이미 플레이리스트에 있는 음악입니다.",
                    409
                )

            # 마지막 위치 다음에 추가
            cursor.execute(
                """
                SELECT
                    COALESCE(MAX(position), 0) + 1
                    AS next_position

                FROM PLAYLIST_TRACK

                WHERE playlist_id = %s
                """,
                (playlist_id,)
            )

            position = cursor.fetchone()["next_position"]

            # 음악 추가
            cursor.execute(
                """
                INSERT INTO PLAYLIST_TRACK
                    (
                        playlist_id,
                        track_id,
                        position,
                        added_by
                    )

                VALUES (%s, %s, %s, %s)
                """,
                (
                    playlist_id,
                    track_id,
                    position,
                    user_id
                )
            )

            conn.commit()

            return jsonify({
                "message": "음악이 추가되었습니다.",
                "playlist_id": playlist_id,
                "track_id": track_id,
                "title": track["title"],
                "position": position
            }), 201

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 4. 플레이리스트에서 음악 삭제
#
# DELETE /api/playlists/4/tracks/2
#
# Body:
# {
#     "user_id": 2
# }
#
# 원본 TRACK 데이터는 삭제되지 않음
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>/tracks/<int:track_id>",
    methods=["DELETE"]
)
def delete_playlist_track(playlist_id, track_id):

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = get_user_id(data)

    if user_id is None:
        return error("올바른 user_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(
                cursor, playlist_id, lock=True
            )

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if playlist["kind"] != "user":
                return error(
                    "사용자 플레이리스트만 수정할 수 있습니다.",
                    403
                )

            if not can_edit(
                cursor,
                playlist_id,
                user_id,
                playlist["owner_id"]
            ):
                return error("음악 삭제 권한이 없습니다.", 403)

            # 플레이리스트에서 음악 삭제
            cursor.execute(
                """
                DELETE FROM PLAYLIST_TRACK

                WHERE playlist_id = %s
                  AND track_id = %s
                """,
                (playlist_id, track_id)
            )

            if cursor.rowcount == 0:
                return error(
                    "플레이리스트에 해당 음악이 없습니다.",
                    404
                )

            conn.commit()

            return jsonify({
                "message": "음악이 삭제되었습니다.",
                "playlist_id": playlist_id,
                "track_id": track_id
            }), 200

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 5. 플레이리스트 이름, 설명, 공개 여부 수정
#
# PATCH /api/playlists/4
#
# Body:
# {
#     "user_id": 2,
#     "title": "새 플레이리스트 이름",
#     "description": "새로운 설명",
#     "is_public": true
# }
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>",
    methods=["PATCH"]
)
def update_playlist(playlist_id):

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = get_user_id(data)

    if user_id is None:
        return error("올바른 user_id가 필요합니다.", 400)

    updates = []
    values = []

    # 제목 변경
    if "title" in data:

        title = data["title"]

        if (
            not isinstance(title, str)
            or not title.strip()
            or len(title) > 100
        ):
            return error("제목은 1~100자여야 합니다.", 400)

        updates.append("title = %s")
        values.append(title.strip())

    # 설명 변경
    if "description" in data:

        description = data["description"]

        if description is not None:
            if (
                not isinstance(description, str)
                or len(description) > 300
            ):
                return error("설명은 300자 이하여야 합니다.", 400)

        updates.append("description = %s")
        values.append(description)

    # 공개 여부 변경
    if "is_public" in data:

        is_public = data["is_public"]

        if type(is_public) is not bool:
            return error(
                "is_public은 true 또는 false여야 합니다.",
                400
            )

        updates.append("is_public = %s")
        values.append(is_public)

    if not updates:
        return error("수정할 항목이 없습니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(
                cursor, playlist_id, lock=True
            )

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if playlist["kind"] != "user":
                return error(
                    "사용자 플레이리스트만 수정할 수 있습니다.",
                    403
                )

            if playlist["owner_id"] != user_id:
                return error(
                    "플레이리스트 소유자만 수정할 수 있습니다.",
                    403
                )

            sql = (
                "UPDATE PLAYLIST SET "
                + ", ".join(updates)
                + " WHERE playlist_id = %s"
            )

            values.append(playlist_id)

            cursor.execute(sql, tuple(values))

            conn.commit()

            return jsonify({
                "message": "플레이리스트가 수정되었습니다.",
                "playlist_id": playlist_id
            }), 200

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 6. 플레이리스트 삭제
#
# DELETE /api/playlists/4
#
# Body:
# {
#     "user_id": 2
# }
#
# 주의: 실제 플레이리스트 전체가 삭제됨
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>",
    methods=["DELETE"]
)
def delete_playlist(playlist_id):

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = get_user_id(data)

    if user_id is None:
        return error("올바른 user_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(
                cursor, playlist_id, lock=True
            )

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if playlist["kind"] != "user":
                return error(
                    "사용자 플레이리스트만 삭제할 수 있습니다.",
                    403
                )

            if playlist["owner_id"] != user_id:
                return error(
                    "플레이리스트 소유자만 삭제할 수 있습니다.",
                    403
                )

            cursor.execute(
                """
                DELETE FROM PLAYLIST
                WHERE playlist_id = %s
                """,
                (playlist_id,)
            )

            conn.commit()

            return jsonify({
                "message": "플레이리스트가 삭제되었습니다.",
                "playlist_id": playlist_id
            }), 200

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# API 7. 공동 작업자 조회
#
# GET /api/playlists/4/members
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>/members",
    methods=["GET"]
)
def get_playlist_members(playlist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(cursor, playlist_id)

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if not check_view_permission(
                cursor, playlist, playlist_id
            ):
                return error("조회 권한이 없습니다.", 403)

            sql = """
                SELECT
                    pm.user_id,
                    u.display_name,
                    u.profile_img,
                    pm.joined_at

                FROM PLAYLIST_MEMBER pm

                JOIN USERS u
                    ON pm.user_id = u.user_id

                WHERE pm.playlist_id = %s

                ORDER BY pm.joined_at
            """

            cursor.execute(sql, (playlist_id,))

            members = cursor.fetchall()

            for member in members:
                member["joined_at"] = (
                    member["joined_at"].isoformat()
                )

            return jsonify({
                "playlist_id": playlist_id,
                "member_count": len(members),
                "members": members
            }), 200

    finally:
        conn.close()


# ============================================================
# API 8. 공동 작업자 초대
#
# POST /api/playlists/4/members
#
# Body:
# {
#     "user_id": 2,
#     "member_id": 4
# }
# ============================================================

@playlist_bp.route(
    "/api/playlists/<int:playlist_id>/members",
    methods=["POST"]
)
def add_playlist_member(playlist_id):

    data = get_body()

    if data is None:
        return error("JSON 데이터를 입력하세요.", 400)

    user_id = get_user_id(data)
    member_id = data.get("member_id")

    if user_id is None:
        return error("올바른 user_id가 필요합니다.", 400)

    if type(member_id) is not int or member_id <= 0:
        return error("올바른 member_id가 필요합니다.", 400)

    conn = get_connection()

    try:
        with conn.cursor() as cursor:

            playlist = find_playlist(
                cursor, playlist_id, lock=True
            )

            if playlist is None:
                return error("플레이리스트가 없습니다.", 404)

            if playlist["kind"] != "user":
                return error(
                    "사용자 플레이리스트만 공동 작업자를 초대할 수 있습니다.",
                    403
                )

            if playlist["owner_id"] != user_id:
                return error(
                    "플레이리스트 소유자만 초대할 수 있습니다.",
                    403
                )

            # 초대할 사용자 존재 여부
            cursor.execute(
                """
                SELECT 1
                FROM USERS
                WHERE user_id = %s
                """,
                (member_id,)
            )

            if cursor.fetchone() is None:
                return error(
                    "초대할 사용자가 존재하지 않습니다.",
                    404
                )

            # 소유자 중복 등록 방지
            if member_id == playlist["owner_id"]:
                return error(
                    "소유자는 이미 플레이리스트에 참여 중입니다.",
                    409
                )

            # 공동 작업자 중복 확인
            cursor.execute(
                """
                SELECT 1
                FROM PLAYLIST_MEMBER

                WHERE playlist_id = %s
                  AND user_id = %s
                """,
                (playlist_id, member_id)
            )

            if cursor.fetchone():
                return error(
                    "이미 공동 작업자로 등록된 사용자입니다.",
                    409
                )

            # 공동 작업자 추가
            cursor.execute(
                """
                INSERT INTO PLAYLIST_MEMBER
                    (playlist_id, user_id)

                VALUES (%s, %s)
                """,
                (playlist_id, member_id)
            )

            conn.commit()

            return jsonify({
                "message": "공동 작업자가 추가되었습니다.",
                "playlist_id": playlist_id,
                "member_id": member_id
            }), 201

    except Exception:
        conn.rollback()
        raise

    finally:
        conn.close()


# ============================================================
# 3. Flask 서버 실행
#
# 단독 실행:
# python playlist.py
#
# 팀 통합:
# spotify.py에서 playlist_bp 등록
# ============================================================

app = Flask(__name__)
app.register_blueprint(playlist_bp)


if __name__ == "__main__":
    app.run(debug=True, port=5000)