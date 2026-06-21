-- join the tables users, songs, song_plays

SELECT
    u.name,
    s.song_name,
    s.artist,
    sp.play_time
FROM song_plays sp
JOIN users u ON sp.user_id = u.user_id
JOIN songs s ON sp.song_id = s.song_id
ORDER BY sp.play_time DESC NULLS LAST;

-- Total plays per song 
SELECT
    s.song_id,
    s.song_name,
    s.artist,
    COUNT(sp.play_id) AS total_plays
FROM songs s
LEFT JOIN song_plays sp ON s.song_id = sp.song_id
GROUP BY s.song_id, s.song_name, s.artist
ORDER BY total_plays DESC;


-- Total plays per user 

SELECT
    u.user_id,
    u.name,
    COUNT(sp.play_id) AS total_plays
FROM users u
LEFT JOIN song_plays sp ON u.user_id = sp.user_id
GROUP BY u.user_id, u.name
ORDER BY total_plays DESC;


-- Top 10 most-played songs
SELECT
    s.song_name,
    s.artist,
    COUNT(sp.play_id) AS play_count
FROM song_plays sp
JOIN songs s ON sp.song_id = s.song_id
GROUP BY s.song_id, s.song_name, s.artist
ORDER BY play_count DESC
LIMIT 10;




-- Each user's most recently played song.

WITH ranked_plays AS (
    SELECT
        u.user_id,
        u.name,
        s.song_name,
        s.artist,
        sp.play_time,
        ROW_NUMBER() OVER (
            PARTITION BY u.user_id
            ORDER BY sp.play_time DESC
        ) AS rn
    FROM song_plays sp
    JOIN users u ON sp.user_id = u.user_id
    JOIN songs s ON sp.song_id = s.song_id
    WHERE sp.play_time IS NOT NULL
)
SELECT
    user_id,
    name,
    song_name AS most_recent_song,
    artist,
    play_time
FROM ranked_plays
WHERE rn = 1
ORDER BY user_id;
 
