-- 스포티파이 DB — 테이블 16개
-- MySQL 8.x · utf8mb4 / utf8mb4_0900_ai_ci · InnoDB
-- 여러 번 돌려도 된다: 맨 위에서 자식 테이블부터 지운다.

CREATE DATABASE IF NOT EXISTS spotify
  DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_0900_ai_ci;
USE spotify;

DROP TABLE IF EXISTS ARTIST_FOLLOW;
DROP TABLE IF EXISTS DOWNLOADED_TRACK;
DROP TABLE IF EXISTS PLAY_HISTORY;
DROP TABLE IF EXISTS SAVED_TRACK;
DROP TABLE IF EXISTS CHART_ENTRY;
DROP TABLE IF EXISTS PLAYLIST_FOLLOW;
DROP TABLE IF EXISTS PLAYLIST_TRACK;
DROP TABLE IF EXISTS PLAYLIST_MEMBER;
DROP TABLE IF EXISTS PLAYLIST;
DROP TABLE IF EXISTS TRACK_TAG;
DROP TABLE IF EXISTS TRACK_ARTIST;
DROP TABLE IF EXISTS TRACK;
DROP TABLE IF EXISTS ALBUM;
DROP TABLE IF EXISTS TAG;
DROP TABLE IF EXISTS ARTIST;
DROP TABLE IF EXISTS USERS;

-- 2-1 사용자 (편집자·차트 주인 「Spotify」도 한 줄)
CREATE TABLE USERS (
  user_id      INT          NOT NULL AUTO_INCREMENT,
  display_name VARCHAR(50)  NOT NULL,
  profile_img  VARCHAR(255) NULL,
  country      CHAR(2)      NOT NULL,
  is_premium   BOOLEAN      NOT NULL DEFAULT FALSE,
  created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-2 아티스트
CREATE TABLE ARTIST (
  artist_id   INT          NOT NULL AUTO_INCREMENT,
  name        VARCHAR(100) NOT NULL,
  profile_img VARCHAR(255) NULL,
  bio         TEXT         NULL,
  header_img  VARCHAR(255) NULL,
  is_verified BOOLEAN      NOT NULL DEFAULT FALSE,
  PRIMARY KEY (artist_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 현재 DB에 추가된 아티스트 팔로우
CREATE TABLE ARTIST_FOLLOW (
  user_id INT NOT NULL,
  artist_id INT NOT NULL,
  followed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, artist_id),
  KEY artist_id (artist_id),
  CONSTRAINT fk_artist_follow_user FOREIGN KEY (user_id) REFERENCES USERS (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_artist_follow_artist FOREIGN KEY (artist_id) REFERENCES ARTIST (artist_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-6 장르·분위기 태그
CREATE TABLE TAG (
  tag_id INT                     NOT NULL AUTO_INCREMENT,
  name   VARCHAR(30)             NOT NULL,
  kind   ENUM('genre','mood')    NOT NULL,
  PRIMARY KEY (tag_id),
  UNIQUE KEY uq_tag_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-3 앨범·EP·싱글
CREATE TABLE ALBUM (
  album_id     INT          NOT NULL AUTO_INCREMENT,
  artist_id    INT          NOT NULL,
  title        VARCHAR(200) NOT NULL,
  album_type   ENUM('album','ep','single','compilation') NOT NULL,
  release_date DATE         NOT NULL,
  cover_url    VARCHAR(255) NOT NULL,
  PRIMARY KEY (album_id),
  CONSTRAINT fk_album_artist FOREIGN KEY (artist_id)
    REFERENCES ARTIST (artist_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-4 곡
CREATE TABLE TRACK (
  track_id    INT          NOT NULL AUTO_INCREMENT,
  album_id    INT          NOT NULL,
  title       VARCHAR(200) NOT NULL,
  track_no    INT          NOT NULL,
  duration_ms INT          NOT NULL,
  is_explicit BOOLEAN      NOT NULL DEFAULT FALSE,
  video_url   VARCHAR(255) NULL,
  video_start_ms INT NULL,
  video_end_ms INT NULL,
  PRIMARY KEY (track_id),
  CONSTRAINT ck_track_duration CHECK (duration_ms > 0),
  CONSTRAINT fk_track_album FOREIGN KEY (album_id)
    REFERENCES ALBUM (album_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-5 곡–아티스트 (다대다 해소)
CREATE TABLE TRACK_ARTIST (
  track_id     INT                  NOT NULL,
  artist_id    INT                  NOT NULL,
  role         ENUM('main','feat')  NOT NULL DEFAULT 'main',
  credit_order INT                  NOT NULL,
  PRIMARY KEY (track_id, artist_id),
  CONSTRAINT fk_track_artist_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE CASCADE,
  CONSTRAINT fk_track_artist_artist FOREIGN KEY (artist_id)
    REFERENCES ARTIST (artist_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-7 곡–태그 (다대다 해소)
CREATE TABLE TRACK_TAG (
  track_id INT NOT NULL,
  tag_id   INT NOT NULL,
  PRIMARY KEY (track_id, tag_id),
  CONSTRAINT fk_track_tag_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE CASCADE,
  CONSTRAINT fk_track_tag_tag FOREIGN KEY (tag_id)
    REFERENCES TAG (tag_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-8 플레이리스트 (사용자·편집자·차트를 kind 로 구분)
CREATE TABLE PLAYLIST (
  playlist_id INT          NOT NULL AUTO_INCREMENT,
  owner_id    INT          NOT NULL,
  title       VARCHAR(100) NOT NULL,
  description VARCHAR(300) NULL,
  kind        ENUM('user','editorial','chart') NOT NULL DEFAULT 'user',
  is_public   BOOLEAN      NOT NULL DEFAULT TRUE,
  cover_url   VARCHAR(255) NULL,
  created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (playlist_id),
  CONSTRAINT fk_playlist_owner FOREIGN KEY (owner_id)
    REFERENCES USERS (user_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-9 공동 작업자 (주인은 PLAYLIST.owner_id, 여기엔 초대된 사람만)
CREATE TABLE PLAYLIST_MEMBER (
  playlist_id INT      NOT NULL,
  user_id     INT      NOT NULL,
  joined_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (playlist_id, user_id),
  CONSTRAINT fk_playlist_member_playlist FOREIGN KEY (playlist_id)
    REFERENCES PLAYLIST (playlist_id) ON DELETE CASCADE,
  CONSTRAINT fk_playlist_member_user FOREIGN KEY (user_id)
    REFERENCES USERS (user_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-10 목록–곡
CREATE TABLE PLAYLIST_TRACK (
  playlist_id INT      NOT NULL,
  track_id    INT      NOT NULL,
  position    INT      NOT NULL,
  added_by    INT      NOT NULL,
  added_at    DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (playlist_id, track_id),
  UNIQUE KEY uq_playlist_track_position (playlist_id, position),
  CONSTRAINT fk_playlist_track_playlist FOREIGN KEY (playlist_id)
    REFERENCES PLAYLIST (playlist_id) ON DELETE CASCADE,
  CONSTRAINT fk_playlist_track_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE CASCADE,
  CONSTRAINT fk_playlist_track_added_by FOREIGN KEY (added_by)
    REFERENCES USERS (user_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-11 목록 저장 (차트 화면 + 버튼 = 한 줄)
CREATE TABLE PLAYLIST_FOLLOW (
  user_id     INT      NOT NULL,
  playlist_id INT      NOT NULL,
  followed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, playlist_id),
  CONSTRAINT fk_playlist_follow_user FOREIGN KEY (user_id)
    REFERENCES USERS (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_playlist_follow_playlist FOREIGN KEY (playlist_id)
    REFERENCES PLAYLIST (playlist_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-12 주간 차트 순위
CREATE TABLE CHART_ENTRY (
  playlist_id INT  NOT NULL,
  chart_date  DATE NOT NULL,
  chart_rank  INT  NOT NULL,
  track_id    INT  NOT NULL,
  PRIMARY KEY (playlist_id, chart_date, chart_rank),
  UNIQUE KEY uq_chart_entry_track (playlist_id, chart_date, track_id),
  CONSTRAINT ck_chart_entry_rank CHECK (chart_rank BETWEEN 1 AND 50),
  CONSTRAINT fk_chart_entry_playlist FOREIGN KEY (playlist_id)
    REFERENCES PLAYLIST (playlist_id) ON DELETE CASCADE,
  CONSTRAINT fk_chart_entry_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-13 좋아요 표시한 곡
CREATE TABLE SAVED_TRACK (
  user_id  INT      NOT NULL,
  track_id INT      NOT NULL,
  saved_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, track_id),
  CONSTRAINT fk_saved_track_user FOREIGN KEY (user_id)
    REFERENCES USERS (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_saved_track_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-14 재생 기록
CREATE TABLE PLAY_HISTORY (
  play_id   BIGINT   NOT NULL AUTO_INCREMENT,
  user_id   INT      NOT NULL,
  track_id  INT      NOT NULL,
  played_at DATETIME NOT NULL,
  ms_played INT      NOT NULL,
  PRIMARY KEY (play_id),
  KEY idx_play_history_user_played (user_id, played_at),
  KEY idx_play_history_track_played (track_id, played_at),
  CONSTRAINT ck_play_history_ms CHECK (ms_played >= 0),
  CONSTRAINT fk_play_history_user FOREIGN KEY (user_id)
    REFERENCES USERS (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_play_history_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;

-- 2-15 다운로드한 곡 (좋아요 표시한 곡 화면의 다운로드 버튼) — 2026-11-20 팀 합의로 추가
CREATE TABLE DOWNLOADED_TRACK (
  user_id       INT      NOT NULL,
  track_id      INT      NOT NULL,
  downloaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (user_id, track_id),
  CONSTRAINT fk_downloaded_track_user FOREIGN KEY (user_id)
    REFERENCES USERS (user_id) ON DELETE CASCADE,
  CONSTRAINT fk_downloaded_track_track FOREIGN KEY (track_id)
    REFERENCES TRACK (track_id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci;
