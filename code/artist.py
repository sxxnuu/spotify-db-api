import os
from flask import Flask, Blueprint, jsonify, request
from flask.json.provider import DefaultJSONProvider
import datetime
import decimal
import pymysql


# ============================================================
# JSON 직렬화 설정
#   date    -> "2024-09-06"  (기본값은 "Fri, 06 Sep 2024 00:00:00 GMT")
#   Decimal -> 숫자(float)   (기본값은 문자열 "0.2222")
# 팀 메인 앱에서도 app.json = AppJSONProvider(app) 로 등록해야 적용된다.
# ============================================================

def _json_default(o):
    if isinstance(o, datetime.date):
        return o.isoformat()
    if isinstance(o, decimal.Decimal):
        return float(o)
    return DefaultJSONProvider.default(o)


class AppJSONProvider(DefaultJSONProvider):
    default = staticmethod(_json_default)


# ============================================================
# 1. Blueprint / MySQL 연결
# ============================================================

artist_bp = Blueprint("artist", __name__)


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

def error(message, status=400):
    return jsonify({"success": False, "error": message}), status

# ============================================================
# API 1. 아티스트 기본 정보 + 월간 청취자 + 추가 메뉴
# GET /api/artists/<artist_id>
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>', methods=['GET'])
def artist_profile(artist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            cur.execute("""
                SELECT
                    a.artist_id,
                    a.name,
                    a.header_img,
                    a.is_verified,
                    (
                        SELECT COUNT(DISTINCT ph.user_id)
                        FROM PLAY_HISTORY ph
                        JOIN TRACK_ARTIST ta
                            ON ph.track_id = ta.track_id
                        WHERE ta.artist_id = a.artist_id
                          AND ph.played_at >= NOW() - INTERVAL 28 DAY
                    ) AS monthly_listeners
                FROM ARTIST a
                WHERE a.artist_id = %s
            """, (artist_id,))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            # TINYINT(1) -> true/false
            artist['is_verified'] = bool(artist['is_verified'])

            # 추가 메뉴 (API 11 통합)
            artist['menu'] = {
                'share': True,
                'concert': True
            }

            return jsonify({
                "success": True,
                "data": artist
            })

    finally:
        conn.close()

# ============================================================
# API 2. 아티스트 팔로우 / 취소 / 상태 조회
# GET    /api/artists/<artist_id>/follow?user_id=2
# POST   /api/artists/<artist_id>/follow
# DELETE /api/artists/<artist_id>/follow
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>/follow', methods=['GET', 'POST', 'DELETE'])
def artist_follow(artist_id):

    body = request.get_json(silent=True) or {}

    if request.method == 'GET':
        user_id = request.args.get('user_id', type=int)
    else:
        user_id = body.get('user_id')

    if not user_id:
        return error("user_id is required")

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # 아티스트 존재 확인
            cur.execute("""
                SELECT artist_id
                FROM ARTIST
                WHERE artist_id = %s
            """, (artist_id,))

            if not cur.fetchone():
                return error("Artist not found", 404)

            # 사용자 존재 확인
            cur.execute("""
                SELECT user_id
                FROM USERS
                WHERE user_id = %s
            """, (user_id,))

            if not cur.fetchone():
                return error("User not found", 404)

            # 팔로우 상태 조회
            if request.method == 'GET':

                cur.execute("""
                    SELECT user_id
                    FROM ARTIST_FOLLOW
                    WHERE user_id = %s
                      AND artist_id = %s
                """, (user_id, artist_id))

                is_following = cur.fetchone() is not None

                return jsonify({
                    "success": True,
                    "user_id": user_id,
                    "artist_id": artist_id,
                    "is_following": is_following
                })

            # 팔로우 추가
            elif request.method == 'POST':

                cur.execute("""
                    INSERT IGNORE INTO ARTIST_FOLLOW
                    (user_id, artist_id)
                    VALUES (%s, %s)
                """, (user_id, artist_id))

                conn.commit()

                return jsonify({
                    "success": True,
                    "message": "Followed",
                    "user_id": user_id,
                    "artist_id": artist_id
                })

            # 팔로우 취소
            elif request.method == 'DELETE':

                cur.execute("""
                    DELETE FROM ARTIST_FOLLOW
                    WHERE user_id = %s
                      AND artist_id = %s
                """, (user_id, artist_id))

                conn.commit()

                return jsonify({
                    "success": True,
                    "message": "Unfollowed",
                    "user_id": user_id,
                    "artist_id": artist_id
                })

    finally:
        conn.close()

# ============================================================
# 3. 아티스트 인기곡
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>/popular-tracks', methods=['GET'])
def artist_popular_tracks(artist_id):
    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # 아티스트 존재 여부 확인
            cur.execute("""
                SELECT artist_id, name
                FROM ARTIST
                WHERE artist_id = %s
            """, (artist_id,))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            # 아티스트 인기곡 조회
            cur.execute("""
                SELECT
                    T.track_id,
                    T.title,
                    T.duration_ms,
                    T.is_explicit,
                    A.album_id,
                    A.title AS album_title,
                    A.cover_url,
                    COUNT(PH.play_id) AS play_count
                FROM TRACK_ARTIST TA
                JOIN TRACK T
                    ON TA.track_id = T.track_id
                JOIN ALBUM A
                    ON T.album_id = A.album_id
                LEFT JOIN PLAY_HISTORY PH
                    ON T.track_id = PH.track_id
                WHERE TA.artist_id = %s
                GROUP BY
                    T.track_id,
                    T.title,
                    T.duration_ms,
                    T.is_explicit,
                    A.album_id,
                    A.title,
                    A.cover_url
                ORDER BY play_count DESC, T.track_id ASC
                LIMIT 10
            """, (artist_id,))

            tracks = cur.fetchall()

            for t in tracks:
                t['is_explicit'] = bool(t['is_explicit'])

            return jsonify({
                "success": True,
                "artist": artist,
                "data": tracks
            })

    finally:
        conn.close()

# ============================================================
# 4. Artist Popular Tracks Play / Shuffle
# ============================================================

# 인기곡 재생
# GET /api/artists/1/play
# 인기곡 TOP 10을 재생 순서대로 queue 반환

@artist_bp.route('/api/artists/<int:artist_id>/play', methods=['GET'])
def artist_play(artist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT artist_id, name
                FROM ARTIST
                WHERE artist_id = %s
            """, (artist_id,))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            cur.execute("""
                SELECT
                    T.track_id,
                    T.title,
                    T.duration_ms,
                    T.is_explicit,
                    A.album_id,
                    A.title AS album_title,
                    A.cover_url,
                    COUNT(PH.play_id) AS play_count

                FROM TRACK_ARTIST TA

                JOIN TRACK T
                    ON TA.track_id = T.track_id

                JOIN ALBUM A
                    ON T.album_id = A.album_id

                LEFT JOIN PLAY_HISTORY PH
                    ON T.track_id = PH.track_id

                WHERE TA.artist_id = %s

                GROUP BY
                    T.track_id,
                    T.title,
                    T.duration_ms,
                    T.is_explicit,
                    A.album_id,
                    A.title,
                    A.cover_url

                ORDER BY play_count DESC, T.track_id ASC

                LIMIT 10
            """, (artist_id,))

            tracks = cur.fetchall()

            for t in tracks:
                t['is_explicit'] = bool(t['is_explicit'])

            return jsonify({
                "success": True,
                "artist": artist,
                "result_count": len(tracks),
                "queue": tracks
            })

    finally:
        conn.close()


# 인기곡 셔플
# GET /api/artists/1/shuffle
# 인기곡 TOP 10을 무작위 순서로 queue 반환

@artist_bp.route('/api/artists/<int:artist_id>/shuffle', methods=['GET'])
def artist_shuffle(artist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            cur.execute("""
                SELECT artist_id, name
                FROM ARTIST
                WHERE artist_id = %s
            """, (artist_id,))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            cur.execute("""
                SELECT *
                FROM (
                    SELECT
                        T.track_id,
                        T.title,
                        T.duration_ms,
                        T.is_explicit,
                        A.album_id,
                        A.title AS album_title,
                        A.cover_url,
                        COUNT(PH.play_id) AS play_count

                    FROM TRACK_ARTIST TA

                    JOIN TRACK T
                        ON TA.track_id = T.track_id

                    JOIN ALBUM A
                        ON T.album_id = A.album_id

                    LEFT JOIN PLAY_HISTORY PH
                        ON T.track_id = PH.track_id

                    WHERE TA.artist_id = %s

                    GROUP BY
                        T.track_id,
                        T.title,
                        T.duration_ms,
                        T.is_explicit,
                        A.album_id,
                        A.title,
                        A.cover_url

                    ORDER BY play_count DESC, T.track_id ASC

                    LIMIT 10
                ) popular_tracks

                ORDER BY RAND()
            """, (artist_id,))

            tracks = cur.fetchall()

            for t in tracks:
                t['is_explicit'] = bool(t['is_explicit'])

            return jsonify({
                "success": True,
                "artist": artist,
                "result_count": len(tracks),
                "queue": tracks
            })

    finally:
        conn.close()

# ============================================================
# API 5. 인기 발매작 조회
# GET /api/artists/<artist_id>/popular-albums
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>/popular-albums', methods=['GET'])
def artist_popular_albums(artist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            # 아티스트 존재 여부 확인
            cur.execute("""
                SELECT artist_id, name
                FROM ARTIST
                WHERE artist_id = %s
            """, (artist_id,))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            # 앨범별 재생 횟수 조회
            cur.execute("""
                SELECT
                    A.album_id,
                    A.title AS album_title,
                    A.album_type,
                    A.release_date,
                    A.cover_url,
                    COUNT(DISTINCT T.track_id) AS track_count,
                    COUNT(PH.play_id) AS play_count
                FROM ALBUM A
                LEFT JOIN TRACK T
                    ON A.album_id = T.album_id
                LEFT JOIN PLAY_HISTORY PH
                    ON T.track_id = PH.track_id
                WHERE A.artist_id = %s
                GROUP BY
                    A.album_id,
                    A.title,
                    A.album_type,
                    A.release_date,
                    A.cover_url
                ORDER BY
                    play_count DESC,
                    A.release_date DESC,
                    A.album_id ASC
            """, (artist_id,))

            albums = cur.fetchall()

            return jsonify({
                "success": True,
                "artist": artist,
                "data": albums
            })

    finally:
        conn.close()

# ============================================================
# API 6. 아티스트 관련 플레이리스트 조회
# GET /api/artists/<artist_id>/playlists
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>/playlists', methods=['GET'])
def artist_playlists(artist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cur:
            # 아티스트 존재 여부 확인
            cur.execute("""
                SELECT artist_id, name
                FROM ARTIST
                WHERE artist_id = %s
            """, (artist_id,))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            # 아티스트 관련 플레이리스트 조회
            cur.execute("""
                SELECT DISTINCT
                    P.playlist_id,
                    P.title AS playlist_title,
                    P.kind,
                    P.cover_url,
                    U.display_name AS owner_name
                FROM PLAYLIST P
                JOIN USERS U
                    ON U.user_id = P.owner_id
                JOIN PLAYLIST_TRACK PT
                    ON PT.playlist_id = P.playlist_id
                JOIN TRACK_ARTIST TA
                    ON TA.track_id = PT.track_id
                WHERE TA.artist_id = %s
                  AND P.is_public = TRUE
            """, (artist_id,))

            playlists = cur.fetchall()

            return jsonify({
                "success": True,
                "artist": artist,
                "data": playlists
            })

    finally:
        conn.close()

# ============================================================
# API 7. 아티스트 상세 프로필 조회
# GET /api/artists/<artist_id>/details?user_id=2
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>/details', methods=['GET'])
def artist_details(artist_id):

    user_id = request.args.get('user_id', type=int)

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # 아티스트 상세 프로필 조회
            cur.execute("""
                SELECT
                    A.artist_id,
                    A.name,
                    A.header_img,
                    A.is_verified,
                    A.bio,
                    (
                        SELECT COUNT(DISTINCT PH.user_id)
                        FROM PLAY_HISTORY PH
                        JOIN TRACK_ARTIST TA
                            ON PH.track_id = TA.track_id
                        WHERE TA.artist_id = A.artist_id
                          AND PH.played_at >= NOW() - INTERVAL 28 DAY
                    ) AS monthly_listeners,
                    EXISTS (
                        SELECT 1
                        FROM ARTIST_FOLLOW AF
                        WHERE AF.artist_id = A.artist_id
                          AND AF.user_id = %s
                    ) AS is_following
                FROM ARTIST A
                WHERE A.artist_id = %s
            """, (user_id, artist_id))

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            artist['is_verified'] = bool(artist['is_verified'])
            artist['is_following'] = bool(artist['is_following'])

            return jsonify({
                "success": True,
                "data": artist
            })

    finally:
        conn.close()

# ============================================================
# API 8. Fans Also Like
# GET /api/artists/<artist_id>/fans-also-like
# ============================================================

@artist_bp.route('/api/artists/<int:artist_id>/fans-also-like', methods=['GET'])
def fans_also_like(artist_id):

    conn = get_connection()

    try:
        with conn.cursor() as cur:

            # 아티스트 존재 여부 확인
            cur.execute("""
                SELECT artist_id, name
                FROM ARTIST
                WHERE artist_id = %(artist_id)s
            """, {"artist_id": artist_id})

            artist = cur.fetchone()

            if not artist:
                return error("Artist not found", 404)

            # 연관 아티스트 유사도 계산 (Jaccard 기반)
            cur.execute("""
                WITH
                artist_listener AS (
                    SELECT DISTINCT TA.artist_id, PH.user_id
                    FROM TRACK_ARTIST TA
                    JOIN PLAY_HISTORY PH
                        ON PH.track_id = TA.track_id
                ),

                artist_genre AS (
                    SELECT DISTINCT TA.artist_id, TT.tag_id
                    FROM TRACK_ARTIST TA
                    JOIN TRACK_TAG TT
                        ON TT.track_id = TA.track_id
                    JOIN TAG TG
                        ON TG.tag_id = TT.tag_id
                    WHERE TG.kind = 'genre'
                ),

                artist_mood AS (
                    SELECT DISTINCT TA.artist_id, TT.tag_id
                    FROM TRACK_ARTIST TA
                    JOIN TRACK_TAG TT
                        ON TT.track_id = TA.track_id
                    JOIN TAG TG
                        ON TG.tag_id = TT.tag_id
                    WHERE TG.kind = 'mood'
                ),

                artist_playlist AS (
                    SELECT DISTINCT TA.artist_id, PT.playlist_id
                    FROM PLAYLIST_TRACK PT
                    JOIN PLAYLIST P
                        ON P.playlist_id = PT.playlist_id
                       AND P.is_public = TRUE
                    JOIN TRACK_ARTIST TA
                        ON TA.track_id = PT.track_id
                ),

                artist_play_count AS (
                    SELECT TA.artist_id, COUNT(*) AS play_count
                    FROM PLAY_HISTORY PH
                    JOIN TRACK_ARTIST TA
                        ON TA.track_id = PH.track_id
                    GROUP BY TA.artist_id
                ),

                target_stats AS (
                    SELECT
                        (SELECT COUNT(*) FROM artist_listener
                         WHERE artist_id = %(artist_id)s) AS listener_count,
                        (SELECT COUNT(*) FROM artist_genre
                         WHERE artist_id = %(artist_id)s) AS genre_count,
                        (SELECT COUNT(*) FROM artist_mood
                         WHERE artist_id = %(artist_id)s) AS mood_count,
                        (SELECT COUNT(*) FROM artist_playlist
                         WHERE artist_id = %(artist_id)s) AS playlist_count
                ),

                candidate_stats AS (
                    SELECT
                        A.artist_id,

                        (SELECT COUNT(*) FROM artist_listener X
                         WHERE X.artist_id = A.artist_id) AS listener_count,

                        (SELECT COUNT(*) FROM artist_genre X
                         WHERE X.artist_id = A.artist_id) AS genre_count,

                        (SELECT COUNT(*) FROM artist_mood X
                         WHERE X.artist_id = A.artist_id) AS mood_count,

                        (SELECT COUNT(*) FROM artist_playlist X
                         WHERE X.artist_id = A.artist_id) AS playlist_count,

                        (SELECT COUNT(*)
                         FROM artist_listener X
                         JOIN artist_listener T
                           ON T.user_id = X.user_id
                          AND T.artist_id = %(artist_id)s
                         WHERE X.artist_id = A.artist_id) AS common_listeners,

                        (SELECT COUNT(*)
                         FROM artist_genre X
                         JOIN artist_genre T
                           ON T.tag_id = X.tag_id
                          AND T.artist_id = %(artist_id)s
                         WHERE X.artist_id = A.artist_id) AS common_genres,

                        (SELECT COUNT(*)
                         FROM artist_mood X
                         JOIN artist_mood T
                           ON T.tag_id = X.tag_id
                          AND T.artist_id = %(artist_id)s
                         WHERE X.artist_id = A.artist_id) AS common_moods,

                        (SELECT COUNT(*)
                         FROM artist_playlist X
                         JOIN artist_playlist T
                           ON T.playlist_id = X.playlist_id
                          AND T.artist_id = %(artist_id)s
                         WHERE X.artist_id = A.artist_id) AS common_playlists

                    FROM ARTIST A
                    WHERE A.artist_id <> %(artist_id)s
                ),

                max_frequency AS (
                    SELECT MAX(play_count) AS max_plays
                    FROM artist_play_count
                    WHERE artist_id <> %(artist_id)s
                ),

                scores AS (
                    SELECT
                        A.artist_id,
                        A.name,
                        A.header_img,

                        CS.common_listeners,
                        CS.common_genres,
                        CS.common_moods,
                        CS.common_playlists,
                        COALESCE(PC.play_count, 0) AS play_count,

                        CASE
                            WHEN TS.listener_count + CS.listener_count
                                 - CS.common_listeners = 0 THEN 0
                            ELSE CS.common_listeners * 1.0 /
                                 (TS.listener_count + CS.listener_count
                                  - CS.common_listeners)
                        END AS listener_similarity,

                        CASE
                            WHEN TS.genre_count + CS.genre_count
                                 - CS.common_genres = 0 THEN 0
                            ELSE CS.common_genres * 1.0 /
                                 (TS.genre_count + CS.genre_count
                                  - CS.common_genres)
                        END AS genre_similarity,

                        CASE
                            WHEN TS.mood_count + CS.mood_count
                                 - CS.common_moods = 0 THEN 0
                            ELSE CS.common_moods * 1.0 /
                                 (TS.mood_count + CS.mood_count
                                  - CS.common_moods)
                        END AS mood_similarity,

                        CASE
                            WHEN TS.playlist_count + CS.playlist_count
                                 - CS.common_playlists = 0 THEN 0
                            ELSE CS.common_playlists * 1.0 /
                                 (TS.playlist_count + CS.playlist_count
                                  - CS.common_playlists)
                        END AS playlist_similarity,

                        CASE
                            WHEN MF.max_plays IS NULL OR MF.max_plays = 0 THEN 0
                            ELSE COALESCE(PC.play_count, 0) * 1.0 / MF.max_plays
                        END AS frequency_similarity

                    FROM ARTIST A
                    JOIN candidate_stats CS
                        ON CS.artist_id = A.artist_id
                    CROSS JOIN target_stats TS
                    CROSS JOIN max_frequency MF
                    LEFT JOIN artist_play_count PC
                        ON PC.artist_id = A.artist_id
                    WHERE A.artist_id <> %(artist_id)s
                )

                SELECT
                    artist_id,
                    name,
                    header_img,
                    common_listeners,
                    common_genres,
                    common_moods,
                    common_playlists,
                    play_count,

                    ROUND(listener_similarity, 4)  AS listener_score,
                    ROUND(genre_similarity, 4)     AS genre_score,
                    ROUND(mood_similarity, 4)      AS mood_score,
                    ROUND(playlist_similarity, 4)  AS playlist_score,
                    ROUND(frequency_similarity, 4) AS frequency_score,

                    ROUND(
                        listener_similarity * 0.40
                        + genre_similarity * 0.25
                        + mood_similarity * 0.15
                        + playlist_similarity * 0.15
                        + frequency_similarity * 0.05,
                        4
                    ) AS final_score

                FROM scores
                ORDER BY final_score DESC, common_listeners DESC, artist_id ASC
                LIMIT 12
            """, {"artist_id": artist_id})

            recommendations = cur.fetchall()

            # 화면에 필요한 아티스트 이름과 사진만 반환
            data = [
                {
                    "name": row["name"],
                    "header_img": row["header_img"]
                }
                for row in recommendations
            ]

            return jsonify({
                "success": True,
                "artist": artist,
                "data": data
            })

    except Exception as e:
        print("fans_also_like error:", e)
        return error("Internal server error", 500)

    finally:
        conn.close()
# ============================================================
# 단독 실행용 Flask 앱
# ============================================================

if __name__ == '__main__':
    from flask import Flask

    app = Flask(__name__)
    app.json = AppJSONProvider(app)
    app.register_blueprint(artist_bp)

    app.run(debug=True, port=5000)