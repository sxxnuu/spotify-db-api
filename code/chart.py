# 인기차트 API  (/api/charts/...)
# 통합할 때는 chart_bp 등록하면 됨
import json
import os
from datetime import date, timedelta

from flask import Blueprint, Flask, request
import pymysql
import pandas as pd
from werkzeug.exceptions import HTTPException

chart_bp = Blueprint('chart', __name__)


# SQL
CHART_TRACKS = """
SELECT c.chart_rank, t.track_id, t.title, al.cover_url,
  (SELECT GROUP_CONCAT(a.name ORDER BY ta.credit_order SEPARATOR ', ')
   FROM TRACK_ARTIST ta JOIN ARTIST a ON a.artist_id = ta.artist_id
   WHERE ta.track_id = t.track_id) AS artists,
  t.is_explicit,
  CASE
    WHEN NOT EXISTS (SELECT 1 FROM CHART_ENTRY p
      WHERE p.playlist_id = c.playlist_id AND p.chart_date = %s)
      THEN 'NO_BASELINE'
    WHEN prev.chart_rank IS NULL THEN 'NEW'
    WHEN prev.chart_rank > c.chart_rank
      THEN CONCAT('▲', prev.chart_rank - c.chart_rank)
    WHEN prev.chart_rank < c.chart_rank
      THEN CONCAT('▼', c.chart_rank - prev.chart_rank)
    ELSE '-'
  END AS rank_change
FROM CHART_ENTRY c
JOIN TRACK t ON t.track_id = c.track_id
JOIN ALBUM al ON al.album_id = t.album_id
LEFT JOIN CHART_ENTRY prev ON prev.playlist_id = c.playlist_id
  AND prev.chart_date = %s AND prev.track_id = c.track_id
WHERE c.playlist_id = %s AND c.chart_date = %s
ORDER BY c.chart_rank;
"""

CHART_HEADER = """
SELECT p.playlist_id, p.title, p.description, p.cover_url,
  u.display_name AS owner_name, u.profile_img,
  %s AS chart_date, COUNT(c.track_id) AS track_count,
  CASE WHEN COUNT(c.track_id) = 0 OR NOT EXISTS (
    SELECT 1 FROM CHART_ENTRY b
    WHERE b.playlist_id = p.playlist_id AND b.chart_date = %s
  ) THEN NULL
    ELSE COUNT(c.track_id) - COUNT(prev.track_id)
  END AS new_entry_count
FROM PLAYLIST p JOIN USERS u ON u.user_id = p.owner_id
LEFT JOIN CHART_ENTRY c ON c.playlist_id = p.playlist_id
  AND c.chart_date = %s
LEFT JOIN CHART_ENTRY prev ON prev.playlist_id = c.playlist_id
  AND prev.chart_date = %s AND prev.track_id = c.track_id
WHERE p.playlist_id = %s AND p.kind = 'chart' AND p.is_public = TRUE
GROUP BY p.playlist_id, u.user_id;
"""

FOLLOW_STATUS = """
SELECT EXISTS (
  SELECT 1 FROM PLAYLIST_FOLLOW
  WHERE user_id = %s AND playlist_id = %s
) AS is_following;
"""

FOLLOW_SAVE = """
INSERT INTO PLAYLIST_FOLLOW (user_id, playlist_id, followed_at)
VALUES (%s, %s, CURRENT_TIMESTAMP)
ON DUPLICATE KEY UPDATE user_id = %s;
"""

FOLLOW_CANCEL = """
DELETE FROM PLAYLIST_FOLLOW
WHERE user_id = %s AND playlist_id = %s;
"""

USER_EXISTS = "SELECT user_id FROM USERS WHERE user_id = %s;"

PUBLIC_CHART_EXISTS = """
SELECT playlist_id FROM PLAYLIST
WHERE playlist_id = %s AND kind = 'chart' AND is_public = TRUE;
"""

# 공개 플레이리스트이거나, 비공개면 주인·공동 작업자일 때만 1
PLAYLIST_ACCESS = """
SELECT (p.is_public = TRUE OR p.owner_id = %s OR EXISTS (
  SELECT 1 FROM PLAYLIST_MEMBER m
  WHERE m.playlist_id = p.playlist_id AND m.user_id = %s
)) AS can_view
FROM PLAYLIST p
WHERE p.playlist_id = %s;
"""

# DB 연결
def connect_db():
    return pymysql.connect(
        host=os.environ.get('MYSQL_HOST', 'localhost'),
        port=int(os.environ.get('MYSQL_PORT', '3306')),
        user=os.environ.get('MYSQL_USER', 'root'),
        password=os.environ.get('MYSQL_PASSWORD', ''),
        database=os.environ.get('MYSQL_DATABASE', 'spotify'),
        charset='utf8mb4', connect_timeout=5,
    )


# 조회
def run_query(sql, params):
    conn = connect_db()
    try:
        return pd.read_sql_query(sql, conn, params=params)
    finally:
        conn.close()


# 저장 및 삭제
def run_write(sql, params):
    conn = connect_db()
    try:
        with conn.cursor() as cursor:
            cursor.execute(sql, params)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def rows(df):
    # 조회 결과를 JSON으로 변환
    return json.loads(df.to_json(orient='records', force_ascii=False,
                                 date_format='iso'))


class InputError(ValueError):
    pass


def json_body():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        raise InputError('JSON 객체를 보내 주세요.')
    return body


def int_input(body, name, minimum=1):
    value = body.get(name)
    # 정수만 받기
    if type(value) is not int or value < minimum:
        raise InputError(f'{name}은 {minimum} 이상의 정수여야 합니다.')
    return value


def query_user_id():
    # GET 요청의 user_id (?user_id=2)
    value = request.args.get('user_id', type=int)
    if value is None or value < 1:
        raise InputError('user_id는 1 이상의 정수여야 합니다. (?user_id=2)')
    return value


def chart_date_input():
    # ?chart_date=2026-11-14 와 비교용 7일 전 날짜
    value = request.args.get('chart_date')
    try:
        if not isinstance(value, str):
            raise ValueError
        chart_date = date.fromisoformat(value)
        if chart_date.isoformat() != value:
            raise ValueError
        prev_date = chart_date - timedelta(days=7)
    except (ValueError, OverflowError):
        raise InputError('chart_date는 YYYY-MM-DD 형식이어야 합니다. (?chart_date=2026-11-14)')
    return chart_date, prev_date


def require_user(user_id):
    if run_query(USER_EXISTS, (user_id,)).empty:
        from flask import abort
        abort(404, description='사용자를 찾을 수 없습니다.')


def require_viewable_playlist(playlist_id, user_id):
    df = run_query(PLAYLIST_ACCESS, (user_id, user_id, playlist_id))
    from flask import abort
    if df.empty:
        abort(404, description='플레이리스트를 찾을 수 없습니다.')
    if not bool(df.iloc[0]['can_view']):
        abort(403, description='비공개 플레이리스트입니다.')


def require_chart(playlist_id):
    if run_query(PUBLIC_CHART_EXISTS, (playlist_id,)).empty:
        from flask import abort
        abort(404, description='공개 차트를 찾을 수 없습니다.')


@chart_bp.errorhandler(InputError)
def invalid_input(error):
    return {'error': str(error)}, 400


@chart_bp.errorhandler(HTTPException)
def http_error(error):
    return {'error': error.description}, error.code


@chart_bp.errorhandler(pymysql.MySQLError)
def database_error(error):
    # DB 오류 응답
    return {'error': 'DB 작업에 실패했습니다. 연결 설정과 테이블을 확인하세요.'}, 500


@chart_bp.errorhandler(pd.errors.DatabaseError)
def dataframe_database_error(error):
    return database_error(error)


# ============================================================
# API 1. 인기차트 상단 정보 조회
#
# GET /api/charts/1?chart_date=2026-11-14
#
# 차트 제목, 설명, 커버, 소유자, 수록곡 수, 신규 진입곡 수 조회
# 신규 진입곡은 7일 전 차트랑 비교해서 계산
# 현재 차트가 비었거나 비교할 차트가 없으면 신규 진입곡 수는 null
#
# 시드 데이터 기준:
# playlist_id = 1, chart_date = 2026-11-14
# 수록곡 15개, 신규 진입곡 6개
# 응답: chart
# ============================================================
@chart_bp.route('/api/charts/<int:playlist_id>', methods=['GET'])
def chart_header(playlist_id):
    chart_date, prev_date = chart_date_input()
    params = (chart_date, prev_date, chart_date, prev_date, playlist_id)
    df = run_query(CHART_HEADER, params)
    if df.empty:
        from flask import abort
        abort(404, description='공개 차트를 찾을 수 없습니다.')
    return {'chart': rows(df)[0]}


# ============================================================
# API 2. 인기차트 수록곡 조회 + 순위 변동
#
# GET /api/charts/1/tracks?chart_date=2026-11-14
#
# chart_date 기준 7일 전 차트랑 비교
#
# rank_change:
# ▲N           → N위 상승
# ▼N           → N위 하락
# -            → 순위 그대로
# NEW          → 신규 진입
# NO_BASELINE  → 비교할 지난주 차트가 없음
#
# 공동 아티스트는 artists에 같이 표시
# 응답: count, tracks
# ============================================================
@chart_bp.route('/api/charts/<int:playlist_id>/tracks', methods=['GET'])
def chart_tracks(playlist_id):
    chart_date, prev_date = chart_date_input()
    require_chart(playlist_id)
    params = (prev_date, prev_date, playlist_id, chart_date)
    df = run_query(CHART_TRACKS, params)
    return {'count': len(df), 'tracks': rows(df)}


# ============================================================
# API 3. 플레이리스트 저장(+ 버튼) 여부 조회 · 저장 · 저장 취소
#
# GET    /api/playlists/1/follow?user_id=2   → 저장 여부
# POST   /api/playlists/1/follow             → 저장     Body: { "user_id": 2 }
# DELETE /api/playlists/1/follow             → 저장 취소 Body: { "user_id": 2 }
#
# 차트(1번)·편집자 플레이리스트·다른 사람의 공개 플레이리스트 모두 같은 API
# 비공개 플레이리스트는 주인·공동 작업자만 저장 가능
# 저장하면 PLAYLIST_FOLLOW 에 한 줄 추가, 취소하면 삭제
# 응답: is_following (true / false)
# ============================================================
@chart_bp.route('/api/playlists/<int:playlist_id>/follow',
                methods=['GET', 'POST', 'DELETE'])
def playlist_follow(playlist_id):
    if request.method == 'GET':
        user_id = query_user_id()
    else:
        user_id = int_input(json_body(), 'user_id')
    require_user(user_id)
    require_viewable_playlist(playlist_id, user_id)
    if request.method == 'POST':
        run_write(FOLLOW_SAVE, (user_id, playlist_id, user_id))
    elif request.method == 'DELETE':
        run_write(FOLLOW_CANCEL, (user_id, playlist_id))
    df = run_query(FOLLOW_STATUS, (user_id, playlist_id))
    return {'user_id': user_id, 'playlist_id': playlist_id,
            'is_following': bool(df.iloc[0]['is_following'])}


# ============================================================
# 미니 플레이어: liked.py 의 API 사용 (PLAY_HISTORY)
#   GET  /api/now-playing?user_id=2  → 현재 곡
#   POST /api/plays                  → 재생 기록 추가  Body: { "user_id": 2, "track_id": 1 }
# ============================================================


# 단독 실행
if __name__ == '__main__':
    if 'MYSQL_PASSWORD' not in os.environ:
        from getpass import getpass
        os.environ['MYSQL_PASSWORD'] = getpass('MySQL 비밀번호: ')
    app = Flask(__name__)
    app.json.ensure_ascii = False
    app.register_blueprint(chart_bp)
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', '5001')),
            debug=False, use_reloader=False)
