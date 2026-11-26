import sqlite3
from pathlib import Path
from movie import Movie

DB_PATH = Path(__file__).with_name("movies.db")

class MovieDatabase:
    """Handles all communication with the SQLite movie database."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = str(db_path)
        self.create_table()
        self.insert_sample_movies()

    def connect(self):
        return sqlite3.connect(self.db_path)

    def create_table(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS movies (
                    movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    genre TEXT NOT NULL,
                    synopsis TEXT NOT NULL,
                    release_year INTEGER NOT NULL,
                    rating REAL NOT NULL CHECK(rating >= 0 AND rating <= 10)
                )
            """)

    def insert_sample_movies(self):
        samples = [
            ("The Dark Knight", "Action", "Batman faces the Joker, a criminal mastermind who brings chaos to Gotham City.", 2008, 9.0),
            ("John Wick", "Action", "An ex-hitman returns to the criminal underworld after a personal tragedy.", 2014, 7.4),
            ("The Avengers", "Action", "Earth's mightiest heroes unite to stop a powerful threat.", 2012, 8.0),
            ("Home Alone", "Comedy", "A young boy is accidentally left behind when his family goes on holiday.", 1990, 7.7),
            ("The Intern", "Comedy", "A seventy-year-old widower becomes an intern at an online fashion company.", 2015, 7.1),
            ("The Conjuring", "Horror", "Paranormal investigators help a family experiencing frightening events in their farmhouse.", 2013, 7.5),
            ("A Quiet Place", "Horror", "A family struggles to survive in a world inhabited by creatures that hunt by sound.", 2018, 7.5),
            ("The Notebook", "Romance", "A young couple fall in love despite differences in their backgrounds.", 2004, 7.8),
            ("La La Land", "Romance", "A musician and an aspiring actor pursue their dreams while falling in love in Los Angeles.", 2016, 8.0),
            ("Interstellar", "Science Fiction", "A group of explorers travels beyond this galaxy to discover whether mankind has a future among the stars.", 2014, 8.7),
            ("The Matrix", "Science Fiction", "A computer hacker discovers that reality is not what it seems.", 1999, 8.7),
            ("Inside Out", "Animation", "A young girl's emotions guide her through a major life transition.", 2015, 8.1),
            ("Coco", "Animation", "A boy travels to the Land of the Dead to discover his family's history.", 2017, 8.4),
        ]
        with self.connect() as conn:
            count = conn.execute("SELECT COUNT(*) FROM movies").fetchone()[0]
            if count == 0:
                conn.executemany("""
                    INSERT INTO movies (title, genre, synopsis, release_year, rating)
                    VALUES (?, ?, ?, ?, ?)
                """, samples)

    def _to_movie(self, row):
        return Movie(*row) if row else None

    def get_all_movies(self):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT movie_id, title, genre, synopsis, release_year, rating
                FROM movies ORDER BY title COLLATE NOCASE
            """).fetchall()
        return [self._to_movie(row) for row in rows]

    def get_movie(self, movie_id):
        with self.connect() as conn:
            row = conn.execute("""
                SELECT movie_id, title, genre, synopsis, release_year, rating
                FROM movies WHERE movie_id = ?
            """, (movie_id,)).fetchone()
        return self._to_movie(row)

    def get_movies_by_genre(self, genre):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT movie_id, title, genre, synopsis, release_year, rating
                FROM movies WHERE genre = ?
                ORDER BY rating DESC, title COLLATE NOCASE
            """, (genre,)).fetchall()
        return [self._to_movie(row) for row in rows]

    def search_movies(self, keyword):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT movie_id, title, genre, synopsis, release_year, rating
                FROM movies WHERE title LIKE ?
                ORDER BY title COLLATE NOCASE
            """, (f"%{keyword}%",)).fetchall()
        return [self._to_movie(row) for row in rows]

    def add_movie(self, title, genre, synopsis, release_year, rating):
        with self.connect() as conn:
            cursor = conn.execute("""
                INSERT INTO movies (title, genre, synopsis, release_year, rating)
                VALUES (?, ?, ?, ?, ?)
            """, (title, genre, synopsis, release_year, rating))
            return cursor.lastrowid

    def update_movie(self, movie_id, title, genre, synopsis, release_year, rating):
        with self.connect() as conn:
            cursor = conn.execute("""
                UPDATE movies
                SET title = ?, genre = ?, synopsis = ?, release_year = ?, rating = ?
                WHERE movie_id = ?
            """, (title, genre, synopsis, release_year, rating, movie_id))
            return cursor.rowcount > 0

    def delete_movie(self, movie_id):
        with self.connect() as conn:
            cursor = conn.execute("DELETE FROM movies WHERE movie_id = ?", (movie_id,))
            return cursor.rowcount > 0
