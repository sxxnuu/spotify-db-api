# 실행: python3 spotify.py
import os
import sys

from flask import Flask

# API 파일(artist·chart·liked·playlist)은 code/ 폴더
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'code'))

from artist import AppJSONProvider, artist_bp
from chart import chart_bp
from liked import liked_bp
from playlist import playlist_bp


def create_app():
    app = Flask(__name__)
    app.json = AppJSONProvider(app)  # artist.py: 날짜는 ISO 문자열, Decimal 은 숫자로
    app.json.ensure_ascii = False
    app.register_blueprint(chart_bp)
    app.register_blueprint(liked_bp)
    app.register_blueprint(playlist_bp)
    app.register_blueprint(artist_bp)

    # 다른 API도 여기 등록하면 됨
    @app.get('/')
    def index():
        return {
            'service': 'Spotify 팀 프로젝트 API',
            'message': 'Postman에서 각 API의 method와 주소에 맞게 요청하세요.',
            'blueprints': ['chart', 'liked', 'playlist', 'artist'],
            'endpoints': [
                {'method': method, 'path': rule.rule}
                for rule in app.url_map.iter_rules()
                if rule.endpoint not in ('static', 'index')
                for method in sorted(rule.methods - {'HEAD', 'OPTIONS'})
            ],
        }

    return app


app = create_app()


if __name__ == '__main__':
    if 'MYSQL_PASSWORD' not in os.environ:
        from getpass import getpass
        os.environ['MYSQL_PASSWORD'] = getpass('MySQL 비밀번호: ')
    app.run(host='127.0.0.1', port=int(os.environ.get('PORT', '5001')),
            debug=False, use_reloader=False)
