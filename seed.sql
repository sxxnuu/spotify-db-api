-- 스포티파이 DB — 샘플 데이터 (화면 4개 재현용, 값은 가상이고 실제 통계가 아니다)
-- schema.sql 을 먼저 돌린다. PLAY_HISTORY 는 NOW() 기준 상대 시각이라 언제 돌려도 「최근 28일」이 맞는다.
USE spotify;

-- ───────── USERS ─────────
-- 1 Spotify(편집자·차트 주인) · 2 깅깅(플레이리스트 주인, 좋아요 18곡) · 3 몽몽(공동 작업자) · 4~12 리스너
INSERT INTO USERS (user_id, display_name, profile_img, country, is_premium, created_at) VALUES
 (1,  'Spotify', 'https://img.example.com/u/spotify.png', 'SE', TRUE,  '2008-10-07 00:00:00'),
 (2,  '깅깅',    'https://img.example.com/u/ggingging.jpg', 'KR', TRUE,  '2021-03-14 21:10:00'),
 (3,  '몽몽',    'https://img.example.com/u/mongmong.jpg',  'KR', TRUE,  '2022-07-02 13:45:00'),
 (4,  '하늘',    NULL, 'KR', FALSE, '2023-01-20 09:00:00'),
 (5,  '바다',    NULL, 'KR', TRUE,  '2023-05-11 18:30:00'),
 (6,  'Mia',     NULL, 'US', TRUE,  '2020-11-02 08:15:00'),
 (7,  'Kenji',   NULL, 'JP', FALSE, '2024-02-29 22:00:00'),
 (8,  '별님',    NULL, 'KR', FALSE, '2024-08-08 08:08:00'),
 (9,  '구름',    NULL, 'KR', TRUE,  '2025-01-01 00:30:00'),
 (10, 'Lucas',   NULL, 'BR', FALSE, '2025-04-17 16:20:00'),
 (11, '민트',    NULL, 'KR', FALSE, '2025-09-09 11:11:00'),
 (12, 'Emma',    NULL, 'GB', TRUE,  '2026-02-03 19:40:00');

-- ───────── ARTIST ─────────
INSERT INTO ARTIST (artist_id, name, profile_img, bio, header_img, is_verified) VALUES
 (1,  'MEOVV', NULL, '2024년 데뷔한 5인조 걸그룹. 고양이처럼 자유롭고 당당한 음악을 한다.', 'https://img.example.com/a/meovv_header.jpg', TRUE),
 (2,  'IVE', NULL,              NULL, 'https://img.example.com/a/ive_header.jpg',    TRUE),
 (3,  'aespa', NULL,            NULL, 'https://img.example.com/a/aespa_header.jpg',  TRUE),
 (4,  'Crush', NULL,            NULL, NULL, TRUE),
 (5,  '아이유', NULL,           NULL, NULL, TRUE),
 (6,  'ROSÉ', NULL,             NULL, NULL, TRUE),
 (7,  'Bruno Mars', NULL,       NULL, NULL, TRUE),
 (8,  'Lady Gaga', NULL,        NULL, NULL, TRUE),
 (9,  'Billie Eilish', NULL,    NULL, NULL, TRUE),
 (10, 'Sabrina Carpenter', NULL,NULL, NULL, TRUE),
 (11, 'Kendrick Lamar', NULL,   NULL, NULL, TRUE),
 (12, 'SZA', NULL,              NULL, NULL, TRUE),
 (13, 'NewJeans', NULL,         NULL, NULL, TRUE),
 (14, 'The Weeknd', NULL,       NULL, NULL, TRUE),
 (15, 'Doja Cat', NULL,         NULL, NULL, FALSE);

-- ───────── TAG ─────────
INSERT INTO TAG (tag_id, name, kind) VALUES
 (1, '케이팝', 'genre'), (2, '팝', 'genre'), (3, '힙합', 'genre'), (4, 'R&B', 'genre'),
 (5, '활기찬', 'mood'),  (6, '업비트', 'mood'), (7, '잔잔한', 'mood'), (8, '감성', 'mood');

-- ───────── ALBUM ─────────
-- MEOVV 는 9개(앨범·EP·싱글), 가장 이른 발매일 2024-09-06 → 「2024 이후 발매」·「9개」
INSERT INTO ALBUM (album_id, artist_id, title, album_type, release_date, cover_url) VALUES
 (1,  1,  'MEOW',                 'single', '2024-09-06', 'https://img.example.com/c/meovv_meow.jpg'),
 (2,  1,  'TOXIC',                'single', '2024-11-18', 'https://img.example.com/c/meovv_toxic.jpg'),
 (3,  1,  'MY EYES OPEN VVIDE',   'ep',     '2025-03-10', 'https://img.example.com/c/meovv_vvide.jpg'),
 (4,  1,  'HANDS UP',             'single', '2025-06-02', 'https://img.example.com/c/meovv_handsup.jpg'),
 (5,  1,  'BURNING UP',           'single', '2025-08-20', 'https://img.example.com/c/meovv_burningup.jpg'),
 (6,  1,  'Nightwalk',            'ep',     '2025-11-03', 'https://img.example.com/c/meovv_nightwalk.jpg'),
 (7,  1,  'Neon Cat',             'single', '2026-02-14', 'https://img.example.com/c/meovv_neoncat.jpg'),
 (8,  1,  'VVORLD',               'album',  '2026-06-01', 'https://img.example.com/c/meovv_vvorld.jpg'),
 (9,  1,  'Winter Paw',           'single', '2026-10-30', 'https://img.example.com/c/meovv_winterpaw.jpg'),
 (10, 2,  'IVE EMPATHY',          'album',  '2025-02-03', 'https://img.example.com/c/ive_empathy.jpg'),
 (11, 3,  'Whiplash',             'ep',     '2024-10-21', 'https://img.example.com/c/aespa_whiplash.jpg'),
 (12, 4,  'Late Night Bus',       'ep',     '2025-05-12', 'https://img.example.com/c/crush_bus.jpg'),
 (13, 5,  'The Winning',          'ep',     '2024-02-20', 'https://img.example.com/c/iu_winning.jpg'),
 (14, 6,  'rosie',                'album',  '2024-12-06', 'https://img.example.com/c/rose_rosie.jpg'),
 (15, 8,  'MAYHEM',               'album',  '2025-03-07', 'https://img.example.com/c/gaga_mayhem.jpg'),
 (16, 9,  'HIT ME HARD AND SOFT', 'album',  '2024-05-17', 'https://img.example.com/c/billie_hmhas.jpg'),
 (17, 10, 'Short n'' Sweet',      'album',  '2024-08-23', 'https://img.example.com/c/sabrina_sns.jpg'),
 (18, 11, 'GNX',                  'album',  '2024-11-22', 'https://img.example.com/c/kendrick_gnx.jpg'),
 (19, 13, 'How Sweet',            'single', '2024-05-24', 'https://img.example.com/c/nj_howsweet.jpg'),
 (20, 14, 'Hurry Up Tomorrow',    'album',  '2025-01-31', 'https://img.example.com/c/weeknd_hut.jpg'),
 (21, 15, 'Vie',                  'album',  '2025-09-26', 'https://img.example.com/c/doja_vie.jpg');

-- ───────── TRACK ─────────  (video_url 이 있으면 「동영상」 표시)
INSERT INTO TRACK (track_id, album_id, title, track_no, duration_ms, is_explicit, video_url, video_start_ms, video_end_ms) VALUES
(1,  1,  'MEOW',                 1, 172340, FALSE, 'https://video.example.com/meovv_meow', 43085, 73085),
(2,  2,  'TOXIC',                1, 168120, FALSE, 'https://video.example.com/meovv_toxic', 42030, 72030),
(3,  3,  'DROP TOP',             1, 181450, FALSE, 'https://video.example.com/meovv_droptop', 45362, 75362),
(4,  3,  'Purr',                 2, 175900, FALSE, NULL, 43975, 73975),
(5,  3,  'VVIDE',                3, 190230, FALSE, NULL, 47557, 77557),
(6,  4,  'HANDS UP',             1, 162870, FALSE, NULL, 40717, 70717),
(7,  5,  'BURNING UP',           1, 178640, FALSE, NULL, 44660, 74660),
(8,  6,  'Nightwalk',            1, 204310, FALSE, NULL, 51077, 81077),
(9,  6,  'Silver Lining',        2, 215770, FALSE, NULL, 53942, 83942),
(10, 7,  'Neon Cat',             1, 169480, FALSE, NULL, 42370, 72370),
(11, 8,  'VVORLD',               1, 186520, FALSE, NULL, 46630, 76630),
(12, 8,  'Starlight',            2, 211040, FALSE, NULL, 52760, 82760),
(13, 8,  'Run Away',             3, 193860, FALSE, NULL, 48465, 78465),
(14, 8,  'Cloud 9',              4, 199330, FALSE, NULL, 49832, 79832),
(15, 9,  'Winter Paw',           1, 207150, FALSE, NULL, 51787, 81787),
(16, 10, 'REBEL HEART',          1, 189600, FALSE, NULL, 47400, 77400),
(17, 10, 'ATTITUDE',             2, 176230, FALSE, NULL, 44057, 74057),
(18, 11, 'Whiplash',             1, 183080, FALSE, 'https://video.example.com/aespa_whiplash', 45770, 75770),
(19, 11, 'Kill It',              2, 171560, TRUE,  NULL, 42890, 72890),
(20, 12, '밤버스',               1, 224870, FALSE, NULL, 56217, 86217),
(21, 12, '너에게로',             2, 238410, FALSE, NULL, 59602, 89602),
(22, 13, 'Shopper',              1, 175630, FALSE, 'https://video.example.com/iu_shopper', 43907, 73907),
(23, 13, 'Holssi',               2, 196280, FALSE, NULL, 49070, 79070),
(24, 14, 'APT.',                 1, 169920, FALSE, 'https://video.example.com/rose_apt', 42480, 72480),
(25, 14, 'number one girl',      2, 216760, FALSE, NULL, 54190, 84190),
(26, 15, 'Abracadabra',          1, 223680, FALSE, 'https://video.example.com/gaga_abracadabra', 55920, 85920),
(27, 15, 'Die With A Smile',     2, 251670, FALSE, NULL, 62917, 92917),
(28, 16, 'BIRDS OF A FEATHER',   1, 210370, FALSE, 'https://video.example.com/billie_birds', 52592, 82592),
(29, 16, 'WILDFLOWER',           2, 261460, FALSE, NULL, 65365, 95365),
(30, 17, 'Espresso',             1, 175460, FALSE, 'https://video.example.com/sabrina_espresso', 43865, 73865),
(31, 17, 'Please Please Please', 2, 186360, FALSE, NULL, 46590, 76590),
(32, 17, 'Taste',                3, 157280, TRUE,  NULL, 39320, 69320),
(33, 18, 'luther',               1, 177600, FALSE, NULL, 44400, 74400),
(34, 18, 'squabble up',          2, 157520, TRUE,  NULL, 39380, 69380),
(35, 18, 'tv off',               3, 220490, TRUE,  NULL, 55122, 85122),
(36, 19, 'How Sweet',            1, 219670, FALSE, 'https://video.example.com/nj_howsweet', 54917, 84917),
(37, 19, 'Bubble Gum',           2, 200430, FALSE, NULL, 50107, 80107),
(38, 20, 'Timeless',             1, 256000, FALSE, NULL, 64000, 94000),
(39, 20, 'Cry For Me',           2, 223560, FALSE, NULL, 55890, 85890),
(40, 21, 'Jealous Type',         1, 192840, FALSE, NULL, 48210, 78210),
(41, 21, 'AAAHH MEN!',           2, 168230, TRUE,  NULL, 42057, 72057);

-- ───────── TRACK_ARTIST ─────────
-- 한 곡 한 아티스트는 main/1. 여러 명인 곡: 20 밤버스(Feat. 아이유) · 21 너에게로(Crush 및 아이유)
-- · 24 APT.(ROSÉ 및 Bruno Mars) · 27 Die With A Smile(Lady Gaga 및 Bruno Mars) · 33 luther(Kendrick Lamar 및 SZA)
INSERT INTO TRACK_ARTIST (track_id, artist_id, role, credit_order) VALUES
 (1,1,'main',1),(2,1,'main',1),(3,1,'main',1),(4,1,'main',1),(5,1,'main',1),
 (6,1,'main',1),(7,1,'main',1),(8,1,'main',1),(9,1,'main',1),(10,1,'main',1),
 (11,1,'main',1),(12,1,'main',1),(13,1,'main',1),(14,1,'main',1),(15,1,'main',1),
 (16,2,'main',1),(17,2,'main',1),
 (18,3,'main',1),(19,3,'main',1),
 (20,4,'main',1),(20,5,'feat',2),
 (21,4,'main',1),(21,5,'main',2),
 (22,5,'main',1),(23,5,'main',1),
 (24,6,'main',1),(24,7,'main',2),(25,6,'main',1),
 (26,8,'main',1),(27,8,'main',1),(27,7,'main',2),
 (28,9,'main',1),(29,9,'main',1),
 (30,10,'main',1),(31,10,'main',1),(32,10,'main',1),
 (33,11,'main',1),(33,12,'main',2),(34,11,'main',1),(35,11,'main',1),
 (36,13,'main',1),(37,13,'main',1),
 (38,14,'main',1),(39,14,'main',1),
 (40,15,'main',1),(41,15,'main',1);

-- ───────── TRACK_TAG ─────────
-- 깅깅 좋아요 18곡 기준 태그 수: 케이팝 15 > 활기찬 11 > 업비트 9 > 감성 4 > 팝 3 → 필터 칩 3개 = 케이팝·활기찬·업비트
INSERT INTO TRACK_TAG (track_id, tag_id) VALUES
 -- 케이팝
 (1,1),(2,1),(3,1),(4,1),(5,1),(6,1),(7,1),(8,1),(9,1),(10,1),(11,1),(12,1),(13,1),(14,1),(15,1),
 (16,1),(17,1),(18,1),(19,1),(20,1),(21,1),(22,1),(23,1),(24,1),(36,1),(37,1),
 -- 팝
 (24,2),(25,2),(26,2),(27,2),(28,2),(29,2),(30,2),(31,2),(32,2),(38,2),(39,2),(40,2),(41,2),
 -- 힙합 · R&B
 (33,3),(34,3),(35,3),
 (20,4),(33,4),(38,4),(39,4),
 -- 활기찬
 (1,5),(2,5),(3,5),(6,5),(7,5),(11,5),(16,5),(18,5),(24,5),(30,5),(36,5),(26,5),
 -- 업비트
 (1,6),(3,6),(6,6),(7,6),(10,6),(17,6),(24,6),(30,6),(36,6),(26,6),
 -- 잔잔한
 (9,7),(15,7),(23,7),(29,7),
 -- 감성
 (9,8),(12,8),(14,8),(15,8),(20,8),(21,8),(22,8),(23,8),(28,8),(29,8),(31,8);

-- ───────── PLAYLIST ─────────
INSERT INTO PLAYLIST (playlist_id, owner_id, title, description, kind, is_public, cover_url, created_at) VALUES
 (1, 1, '인기곡 글로벌', '이번 주 전 세계에서 가장 많이 들은 곡. 매주 업데이트.', 'chart',     TRUE, 'https://img.example.com/p/top_global.jpg', '2017-01-01 00:00:00'),
 (2, 1, 'K-Pop ON! (온)', '지금 가장 뜨거운 케이팝. 커버: MEOVV',               'editorial', TRUE, 'https://img.example.com/p/kpop_on.jpg',    '2018-05-01 00:00:00'),
 (3, 1, 'New Music Friday Korea', '이번 주 새로 나온 국내 음악',               'editorial', TRUE, 'https://img.example.com/p/nmf_korea.jpg',  '2019-03-01 00:00:00'),
 (4, 2, '🐱 깅깅의 드라이브 🚗', '창문 열고 듣는 노래',                        'user',      TRUE, NULL,                                       '2026-09-20 22:14:00'),
 (5, 3, '몽몽 작업용 🎧',  NULL,                                               'user',      FALSE, NULL,                                      '2026-10-05 10:00:00');

-- 공동 작업자: 깅깅 목록(4)에 몽몽(3)을 초대
INSERT INTO PLAYLIST_MEMBER (playlist_id, user_id, joined_at) VALUES
 (4, 3, '2026-09-21 19:02:00');

-- ───────── PLAYLIST_TRACK ─────────
-- 4번(깅깅 목록) 16곡, 합계 3,127,000ms ≈ 52분. 앞 4곡(MEOW·APT.·Whiplash·Espresso)이 커버 모자이크
INSERT INTO PLAYLIST_TRACK (playlist_id, track_id, position, added_by, added_at) VALUES
 (4, 1,  1,  2, '2026-09-20 22:15:00'),
 (4, 24, 2,  2, '2026-09-20 22:16:00'),
 (4, 18, 3,  2, '2026-09-20 22:17:00'),
 (4, 30, 4,  2, '2026-09-20 22:18:00'),
 (4, 3,  5,  2, '2026-09-20 22:19:00'),
 (4, 36, 6,  3, '2026-09-21 19:05:00'),
 (4, 22, 7,  3, '2026-09-21 19:06:00'),
 (4, 28, 8,  2, '2026-09-25 23:40:00'),
 (4, 26, 9,  2, '2026-09-25 23:41:00'),
 (4, 10, 10, 3, '2026-10-02 08:30:00'),
 (4, 20, 11, 2, '2026-10-02 21:00:00'),
 (4, 27, 12, 2, '2026-10-10 20:12:00'),
 (4, 16, 13, 3, '2026-10-14 12:00:00'),
 (4, 12, 14, 2, '2026-10-20 00:45:00'),
 (4, 4,  15, 2, '2026-11-01 17:30:00'),
 (4, 40, 16, 3, '2026-11-08 09:10:00'),
 -- 편집자 목록 2 (K-Pop ON!) — MEOVV 곡 수록
 (2, 15, 1, 1, '2026-10-30 00:00:00'),
 (2, 16, 2, 1, '2026-10-01 00:00:00'),
 (2, 3,  3, 1, '2026-03-10 00:00:00'),
 (2, 18, 4, 1, '2025-10-21 00:00:00'),
 (2, 22, 5, 1, '2025-02-20 00:00:00'),
 (2, 11, 6, 1, '2026-06-01 00:00:00'),
 (2, 36, 7, 1, '2025-05-24 00:00:00'),
 -- 편집자 목록 3 (New Music Friday Korea) — MEOVV 신곡
 (3, 15, 1, 1, '2026-10-30 00:00:00'),
 (3, 21, 2, 1, '2026-10-30 00:00:00'),
 (3, 40, 3, 1, '2026-10-30 00:00:00'),
 -- 몽몽 비공개 목록
 (5, 9,  1, 3, '2026-10-05 10:01:00'),
 (5, 29, 2, 3, '2026-10-05 10:02:00'),
 (5, 23, 3, 3, '2026-10-05 10:03:00');

-- ───────── PLAYLIST_FOLLOW ─────────  (차트 화면 + 버튼)
INSERT INTO PLAYLIST_FOLLOW (user_id, playlist_id, followed_at) VALUES
 (2, 1, '2026-08-01 12:00:00'), (2, 2, '2026-08-01 12:01:00'),
 (3, 1, '2026-09-01 09:00:00'), (4, 1, '2026-09-15 20:00:00'),
 (5, 2, '2026-10-03 18:00:00'), (6, 1, '2026-01-10 07:30:00'),
 (8, 3, '2026-11-01 10:00:00'), (3, 4, '2026-09-21 19:03:00');

-- ───────── CHART_ENTRY ─────────  인기곡 글로벌(1), 두 주 × 15위
-- 2026-11-07
INSERT INTO CHART_ENTRY (playlist_id, chart_date, chart_rank, track_id) VALUES
 (1,'2026-11-07',1,24),(1,'2026-11-07',2,28),(1,'2026-11-07',3,27),(1,'2026-11-07',4,26),(1,'2026-11-07',5,33),
 (1,'2026-11-07',6,30),(1,'2026-11-07',7,38),(1,'2026-11-07',8,18),(1,'2026-11-07',9,34),(1,'2026-11-07',10,29),
 (1,'2026-11-07',11,31),(1,'2026-11-07',12,32),(1,'2026-11-07',13,35),(1,'2026-11-07',14,39),(1,'2026-11-07',15,36);
-- 2026-11-14: 지난주 곡 9개 유지(오르고 내림 섞임) + 새 항목 6개(40·15·16·41·25·22)
INSERT INTO CHART_ENTRY (playlist_id, chart_date, chart_rank, track_id) VALUES
 (1,'2026-11-14',1,28),(1,'2026-11-14',2,24),(1,'2026-11-14',3,40),(1,'2026-11-14',4,33),(1,'2026-11-14',5,27),
 (1,'2026-11-14',6,15),(1,'2026-11-14',7,18),(1,'2026-11-14',8,26),(1,'2026-11-14',9,30),(1,'2026-11-14',10,16),
 (1,'2026-11-14',11,29),(1,'2026-11-14',12,38),(1,'2026-11-14',13,41),(1,'2026-11-14',14,25),(1,'2026-11-14',15,22);

-- ───────── SAVED_TRACK ─────────  깅깅(2) 18곡 — 피처링 곡 20 밤버스 포함
INSERT INTO SAVED_TRACK (user_id, track_id, saved_at) VALUES
 (2, 1,  '2026-09-07 20:00:00'), (2, 2,  '2026-09-12 21:30:00'), (2, 3,  '2026-09-18 08:10:00'),
 (2, 6,  '2026-09-22 23:05:00'), (2, 7,  '2026-09-28 12:40:00'), (2, 10, '2026-10-01 07:55:00'),
 (2, 11, '2026-10-04 19:20:00'), (2, 16, '2026-10-07 22:00:00'), (2, 17, '2026-10-09 18:45:00'),
 (2, 18, '2026-10-12 13:15:00'), (2, 20, '2026-10-15 01:30:00'), (2, 21, '2026-10-18 16:00:00'),
 (2, 22, '2026-10-21 10:10:00'), (2, 24, '2026-10-25 21:21:00'), (2, 28, '2026-10-29 23:59:00'),
 (2, 30, '2026-11-02 08:00:00'), (2, 33, '2026-11-06 17:17:00'), (2, 36, '2026-11-12 22:30:00'),
 -- 다른 사용자 몇 줄
 (3, 9,  '2026-10-05 10:05:00'), (3, 15, '2026-11-01 11:00:00'),
 (4, 1,  '2026-10-11 14:00:00'), (6, 28, '2026-08-30 09:00:00');

-- ───────── PLAY_HISTORY ─────────  NOW() 기준. MEOVV 를 최근 28일에 들은 사람 = 2·3·4·5·6·7·8 → 7명
-- 9·10번은 35~40일 전에만 들어서 월별 리스너에서 빠진다
INSERT INTO PLAY_HISTORY (user_id, track_id, played_at, ms_played) VALUES
 (2, 15, NOW() - INTERVAL 3 DAY,     207150),
 (2, 3,  NOW() - INTERVAL 2 DAY,     181450),
 (2, 24, NOW() - INTERVAL 1 DAY,     169920),
 (2, 30, NOW() - INTERVAL 5 HOUR,    120000),
 (2, 1,  NOW() - INTERVAL 10 MINUTE, 95000),   -- 깅깅 미니 플레이어 = MEOW (좋아요 곡 → 체크 표시)
 (3, 1,  NOW() - INTERVAL 20 DAY,    172340),
 (3, 9,  NOW() - INTERVAL 1 DAY,     215770),
 (3, 15, NOW() - INTERVAL 30 MINUTE, 60000),
 (4, 2,  NOW() - INTERVAL 12 DAY,    168120),
 (4, 1,  NOW() - INTERVAL 4 DAY,     172340),
 (5, 11, NOW() - INTERVAL 27 DAY,    186520),
 (5, 22, NOW() - INTERVAL 2 DAY,     175630),
 (6, 7,  NOW() - INTERVAL 15 DAY,    178640),
 (6, 28, NOW() - INTERVAL 6 HOUR,    210370),
 (7, 10, NOW() - INTERVAL 9 DAY,     169480),
 (7, 26, NOW() - INTERVAL 3 HOUR,    223680),
 (8, 15, NOW() - INTERVAL 1 DAY,     207150),
 (8, 13, NOW() - INTERVAL 8 DAY,     30000),
 (9, 1,  NOW() - INTERVAL 35 DAY,    172340),
 (9, 24, NOW() - INTERVAL 2 DAY,     169920),
 (10, 2, NOW() - INTERVAL 40 DAY,    168120),
 (10, 33, NOW() - INTERVAL 6 DAY,    177600),
 (11, 30, NOW() - INTERVAL 1 DAY,    175460),
 (12, 27, NOW() - INTERVAL 4 DAY,    251670),
 (12, 38, NOW() - INTERVAL 45 DAY,   0);

-- ───────── DOWNLOADED_TRACK ─────────  (2026-11-20 추가)
-- 깅깅(2)은 다운로드한 곡이 없다 → 캡처처럼 다운로드 버튼이 꺼진 상태
-- 몽몽(3)은 좋아요한 2곡을 모두 다운로드 → 버튼이 켜진 상태
INSERT INTO DOWNLOADED_TRACK (user_id, track_id, downloaded_at) VALUES
 (3, 9,  '2026-10-05 10:10:00'),
 (3, 15, '2026-11-01 11:05:00');


-- ───────── ARTIST_FOLLOW (현재 DB에 추가된 데이터) ─────────
INSERT INTO ARTIST_FOLLOW (user_id, artist_id, followed_at) VALUES
 (2, 1, '2026-11-20 00:54:41');
