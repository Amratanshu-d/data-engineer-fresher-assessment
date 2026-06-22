# Data Engineer Fresher Assessment — Music Streaming Pipeline

A small data pipeline demonstrating relational database design, SQL querying
(joins, aggregations, window functions), and Python-based data cleaning,
built for the Data Engineer (Fresher) Practical Assessment.

## Tech Stack

- **PostgreSQL 16** — running in Docker
- **Python 3.8+** with `pandas` — for data cleaning
- **Docker Desktop** — local database environment
- **Git / GitHub** — version control

## Repository Structure

```
DataEngineer_Assessment/
├── sql/
│   ├── 01_schema.sql          # Table definitions (users, songs, song_plays)
│   └── 02_sql_queries.sql     # Joins, aggregations, window function queries
├── python/
│   └── 03_clean_song_plays.py # Data cleaning script (Task 3)
├── data/
│   ├── users.csv
│   ├── songs.csv
│   └── song_plays_raw.csv     # Intentionally contains duplicates/nulls
├── requirements.txt
├── .gitignore
└── README.md
```

## Database Schema

| Table | Columns |
|---|---|
| `users` | `user_id`, `user_name`, `email` |
| `songs` | `song_id`, `song_title`, `artist` |
| `song_plays` | `play_id`, `user_id`, `song_id`, `play_timestamp` |

`song_plays_raw.csv` intentionally includes one duplicate play event and
three rows with a missing critical field — these are real, unmodified
issues used to demonstrate the cleaning logic in Task 3, not a data error.

## Prerequisites

- [Docker Desktop](https://www.docker.com/products/docker-desktop/) installed and running
- [Python 3.8+](https://www.python.org/downloads/) installed
- [Git](https://git-scm.com/downloads) installed

## Setup — From a Clean Machine

### 1. Clone this repository
```bash
git clone https://github.com/<your-username>/<your-repo-name>.git
cd <your-repo-name>
```

### 2. Start PostgreSQL in Docker
```bash
docker run --name local-postgres -e POSTGRES_PASSWORD=yourpassword -p 5432:5432 -v pgdata:/var/lib/postgresql/data -d postgres:16
```
> Replace `yourpassword` with your own password. Verify it started cleanly:
> `docker logs local-postgres` should end with `database system is ready to accept connections`.

### 3. Create the database
```bash
docker exec local-postgres psql -U postgres -c "CREATE DATABASE music_db;"
```

### 4. Create the schema
```bash
docker cp sql/01_schema.sql local-postgres:/tmp/01_schema.sql
docker exec local-postgres psql -U postgres -d music_db -f /tmp/01_schema.sql
```

### 5. Load the sample data
```bash
docker cp data/users.csv local-postgres:/tmp/users.csv
docker cp data/songs.csv local-postgres:/tmp/songs.csv
docker cp data/song_plays_raw.csv local-postgres:/tmp/song_plays_raw.csv

docker exec local-postgres psql -U postgres -d music_db -c "\copy users(user_id, user_name, email) FROM '/tmp/users.csv' WITH (FORMAT csv, HEADER true)"
docker exec local-postgres psql -U postgres -d music_db -c "\copy songs(song_id, song_title, artist) FROM '/tmp/songs.csv' WITH (FORMAT csv, HEADER true)"
docker exec local-postgres psql -U postgres -d music_db -c "\copy song_plays(play_id, user_id, song_id, play_timestamp) FROM '/tmp/song_plays_raw.csv' WITH (FORMAT csv, HEADER true)"
```

### 6. Verify the load
```bash
docker exec local-postgres psql -U postgres -d music_db -c "SELECT 'users', COUNT(*) FROM users UNION ALL SELECT 'songs', COUNT(*) FROM songs UNION ALL SELECT 'song_plays', COUNT(*) FROM song_plays;"
```
Expected: `users = 10`, `songs = 8`, `song_plays = 21`.

### 7. Run the SQL queries (Task 2)
```bash
docker cp sql/02_sql_queries.sql local-postgres:/tmp/02_sql_queries.sql
docker exec local-postgres psql -U postgres -d music_db -f /tmp/02_sql_queries.sql
```
(Alternatively, open `sql/02_sql_queries.sql` in pgAdmin's Query Tool connected
to `localhost:5432` and run it there.)

### 8. Run the Python cleaning script (Task 3)
```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # Mac/Linux

pip install -r requirements.txt
python python/03_clean_song_plays.py
```
This prints a before/after cleaning summary to the console and writes
`song_plays_cleaned.csv` in the project root.

## Notes on Data Cleaning Logic (Task 3)

- Duplicate plays are detected by `(user_id, song_id, play_timestamp)`,
  **not** `play_id` — two rows can represent the same play event with
  different surrogate IDs, which a plain whole-row duplicate check would miss.
- Rows missing `user_id`, `song_id`, or `play_timestamp` are dropped, since
  they cannot be joined or ranked meaningfully.
- `play_timestamp` is standardized from `M/D/YYYY H:MM` to ISO format
  (`YYYY-MM-DD HH:MM:SS`).

## Author

Amratanshu Dwivedi
