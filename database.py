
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

    # 1. CREATE TABLE
    def create_table(self):
        with self.connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS movies (
                    movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    genre TEXT NOT NULL,
                    synopsis TEXT NOT NULL,
                    release_year INTEGER NOT NULL,
                    rating REAL NOT NULL
                        CHECK(rating >= 0 AND rating <= 10)
                )
            """)

    # 2. INSERT 80 SAMPLE MOVIES
    def insert_sample_movies(self):

        movies = [

            # ACTION (10 MOVIES)
            ("The Dark Knight", "Action", "Batman faces the Joker, a criminal mastermind who brings chaos to Gotham City.", 2008, 9.0),
            ("John Wick", "Action", "An ex-hitman returns to the criminal underworld after a personal tragedy.", 2014, 7.4),
            ("The Avengers", "Action", "Earth's mightiest heroes unite to stop a powerful threat.", 2012, 8.0),
            ("Mission Impossible Fallout", "Action", "An agent races against time to stop a dangerous global threat.", 2018, 7.7),
            ("Fast and Furious 7", "Action", "A racing team faces a new enemy seeking revenge.", 2015, 7.1),
            ("Top Gun Maverick", "Action", "A talented pilot returns to train a new generation of aviators.", 2022, 8.2),
            ("Gladiator", "Action", "A Roman general seeks justice after betrayal by the emperor.", 2000, 8.5),
            ("Mad Max Fury Road", "Action", "Survivors travel across a dangerous desert wasteland.", 2015, 8.1),
            ("Black Panther", "Action", "A new king protects his technologically advanced African nation.", 2018, 7.3),
            ("Spider Man No Way Home", "Action", "Spider-Man faces challenges after his identity becomes public.", 2021, 8.2),

            # COMEDY (10 MOVIES)
            ("Home Alone", "Comedy", "A young boy is accidentally left behind when his family goes on holiday.", 1990, 7.7),
            ("The Intern", "Comedy", "A seventy-year-old widower becomes an intern at an online fashion company.", 2015, 7.1),
            ("Mr Bean's Holiday", "Comedy", "Mr Bean travels to France and experiences a series of funny adventures.", 2007, 6.4),
            ("The Hangover", "Comedy", "Three friends try to remember what happened during a wild night in Las Vegas.", 2009, 7.7),
            ("Jumanji Welcome to the Jungle", "Comedy", "Four teenagers enter a mysterious video game and work together to escape.", 2017, 6.9),
            ("Paddington", "Comedy", "A friendly bear moves to London and finds a new family.", 2014, 7.3),
            ("Free Guy", "Comedy", "A bank teller discovers that he is a character inside a video game.", 2021, 7.1),
            ("The Mask", "Comedy", "A shy bank employee discovers a mysterious mask with magical powers.", 1994, 7.0),
            ("Yes Man", "Comedy", "A man decides to change his life by saying yes to every opportunity.", 2008, 6.8),
            ("Night at the Museum", "Comedy", "A museum guard discovers that the exhibits come alive at night.", 2006, 6.5),

            # DRAMA (10 MOVIES)
            ("The Shawshank Redemption", "Drama", "Two prisoners develop a friendship while hoping for a better future.", 1994, 9.3),
            ("Forrest Gump", "Drama", "A kind-hearted man experiences several important moments in American history.", 1994, 8.8),
            ("The Pursuit of Happyness", "Drama", "A father works hard to build a better life for himself and his son.", 2006, 8.0),
            ("The Green Mile", "Drama", "A prison guard meets an unusual prisoner with a remarkable gift.", 1999, 8.6),
            ("A Beautiful Mind", "Drama", "A brilliant mathematician faces personal challenges while pursuing his work.", 2001, 8.2),
            ("The Social Network", "Drama", "A university student creates a social networking platform that changes the world.", 2010, 7.8),
            ("Good Will Hunting", "Drama", "A young man with exceptional mathematical talent discovers his potential.", 1997, 8.3),
            ("The Theory of Everything", "Drama", "A young scientist pursues his studies while facing personal challenges.", 2014, 7.7),
            ("Wonder", "Drama", "A young boy enters school and teaches others about kindness and acceptance.", 2017, 7.9),
            ("The Whale", "Drama", "A teacher attempts to reconnect with his daughter and rebuild their relationship.", 2022, 7.6),

            # SCI-FI (10 MOVIES)
            ("Interstellar", "Sci-Fi", "A group of explorers travels beyond this galaxy to discover whether mankind has a future among the stars.", 2014, 8.7),
            ("The Matrix", "Sci-Fi", "A computer hacker discovers that reality is not what it seems.", 1999, 8.7),
            ("Inception", "Sci-Fi", "A skilled thief enters people's dreams to steal and plant ideas.", 2010, 8.8),
            ("Avatar", "Sci-Fi", "A human joins an alien community on a distant moon.", 2009, 7.9),
            ("Dune", "Sci-Fi", "A young nobleman travels to a dangerous desert planet with valuable resources.", 2021, 8.0),
            ("The Martian", "Sci-Fi", "An astronaut struggles to survive alone on Mars.", 2015, 8.0),
            ("Arrival", "Sci-Fi", "A linguist is recruited to communicate with mysterious visitors from space.", 2016, 7.9),
            ("Ready Player One", "Sci-Fi", "A teenager enters a virtual reality world to search for a hidden prize.", 2018, 7.4),
            ("Edge of Tomorrow", "Sci-Fi", "A soldier repeatedly relives the same day during an alien invasion.", 2014, 7.9),
            ("Tenet", "Sci-Fi", "An agent discovers a technology that changes the direction of time.", 2020, 7.3),

            # HORROR (10 MOVIES)
            ("The Conjuring", "Horror", "Paranormal investigators help a family experiencing frightening events in their farmhouse.", 2013, 7.5),
            ("A Quiet Place", "Horror", "A family struggles to survive in a world inhabited by creatures that hunt by sound.", 2018, 7.5),
            ("IT", "Horror", "A group of children face a mysterious evil entity in their town.", 2017, 7.3),
            ("Insidious", "Horror", "A family experiences disturbing supernatural events after their son enters a mysterious state.", 2010, 6.8),
            ("Annabelle", "Horror", "A mysterious doll brings frightening events into a family's home.", 2014, 5.4),
            ("Smile", "Horror", "A doctor experiences strange events after witnessing a disturbing incident.", 2022, 6.5),
            ("The Ring", "Horror", "A journalist investigates a mysterious videotape connected to strange events.", 2002, 7.1),
            ("Get Out", "Horror", "A young man visits his girlfriend's family and discovers a disturbing secret.", 2017, 7.8),
            ("Hereditary", "Horror", "A family experiences mysterious events following the death of their grandmother.", 2018, 7.3),
            ("The Nun", "Horror", "A priest and a young nun investigate a mysterious event at a Romanian abbey.", 2018, 5.3),

            # ROMANCE (10 MOVIES)
            ("The Notebook", "Romance", "A young couple fall in love despite differences in their backgrounds.", 2004, 7.8),
            ("La La Land", "Romance", "A musician and an aspiring actor pursue their dreams while falling in love in Los Angeles.", 2016, 8.0),
            ("Titanic", "Romance", "Two people from different social backgrounds fall in love aboard a famous ship.", 1997, 7.9),
            ("Me Before You", "Romance", "A young woman develops a close connection with a man she cares for.", 2016, 7.4),
            ("The Fault in Our Stars", "Romance", "Two teenagers meet at a support group and develop a meaningful relationship.", 2014, 7.7),
            ("Notting Hill", "Romance", "A bookstore owner meets a famous actress and their lives change.", 1999, 7.2),
            ("Pride and Prejudice", "Romance", "A young woman and a wealthy gentleman gradually develop feelings for each other.", 2005, 7.8),
            ("About Time", "Romance", "A young man discovers he can travel through time and tries to improve his life.", 2013, 7.8),
            ("Crazy Rich Asians", "Romance", "A woman discovers her boyfriend comes from an extremely wealthy family.", 2018, 6.9),
            ("Five Feet Apart", "Romance", "Two teenagers develop feelings for each other while staying in hospital.", 2019, 7.2),

            # ANIMATION (10 MOVIES)
            ("Inside Out", "Animation", "A young girl's emotions guide her through a major life transition.", 2015, 8.1),
            ("Coco", "Animation", "A boy travels to the Land of the Dead to discover his family's history.", 2017, 8.4),
            ("Finding Nemo", "Animation", "A clownfish travels across the ocean to find his missing son.", 2003, 8.2),
            ("Zootopia", "Animation", "A rabbit police officer teams up with a fox to solve a mystery.", 2016, 8.0),
            ("Frozen", "Animation", "Two sisters discover the importance of family and acceptance.", 2013, 7.4),
            ("Toy Story", "Animation", "Toys come to life when humans are not around.", 1995, 8.3),
            ("Up", "Animation", "An elderly man travels to South America in a house lifted by balloons.", 2009, 8.3),
            ("Ratatouille", "Animation", "A rat dreams of becoming a chef in a famous Paris restaurant.", 2007, 8.1),
            ("How to Train Your Dragon", "Animation", "A young Viking befriends a dragon and changes his community.", 2010, 8.1),
            ("Spirited Away", "Animation", "A young girl enters a mysterious world of spirits and must find her way home.", 2001, 8.6),

            # ADVENTURE (10 MOVIES)
            ("Jumanji", "Adventure", "Two children discover a mysterious board game that brings its dangers to life.", 1995, 7.1),
            ("The Lord of the Rings The Fellowship of the Ring", "Adventure", "A group of companions begins a dangerous journey to destroy a powerful ring.", 2001, 8.9),
            ("Pirates of the Caribbean", "Adventure", "A pirate captain searches for a mysterious treasure and faces supernatural dangers.", 2003, 8.1),
            ("Jurassic Park", "Adventure", "Scientists visit a theme park where dinosaurs have been brought back to life.", 1993, 8.2),
            ("Indiana Jones Raiders of the Lost Ark", "Adventure", "An archaeologist races to find a legendary ancient artifact.", 1981, 8.4),
            ("The Mummy", "Adventure", "Explorers accidentally awaken an ancient Egyptian force.", 1999, 7.1),
            ("Life of Pi", "Adventure", "A young man survives a shipwreck and shares a lifeboat with a tiger.", 2012, 7.9),
            ("Journey to the Center of the Earth", "Adventure", "A group of explorers discovers a hidden world beneath the Earth's surface.", 2008, 5.8),
            ("National Treasure", "Adventure", "A historian searches for a hidden treasure using historical clues.", 2004, 6.9),
            ("The Jungle Book", "Adventure", "A young boy raised in the jungle discovers where he belongs.", 2016, 7.4),
        ]

        with self.connect() as conn:
            for movie in movies:
                conn.execute("""
                    INSERT INTO movies
                    (title, genre, synopsis, release_year, rating)
                    SELECT ?, ?, ?, ?, ?
                    WHERE NOT EXISTS (
                        SELECT 1 FROM movies WHERE title = ?
                    )
                """, (*movie, movie[0]))

    # CONVERT DATABASE ROW INTO MOVIE OBJECT
    def _to_movie(self, row):
        return Movie(*row) if row else None

    # 3. RETRIEVE ALL MOVIES
    def get_all_movies(self):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT movie_id, title, genre, synopsis,
                       release_year, rating
                FROM movies
                ORDER BY title COLLATE NOCASE
            """).fetchall()

        return [self._to_movie(row) for row in rows]

    # RETRIEVE ONE MOVIE
    def get_movie(self, movie_id):
        with self.connect() as conn:
            row = conn.execute("""
                SELECT movie_id, title, genre, synopsis,
                       release_year, rating
                FROM movies
                WHERE movie_id = ?
            """, (movie_id,)).fetchone()

        return self._to_movie(row)

    # FILTER MOVIES BY GENRE
    def get_movies_by_genre(self, genre):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT movie_id, title, genre, synopsis,
                       release_year, rating
                FROM movies
                WHERE genre = ?
                ORDER BY rating DESC, title COLLATE NOCASE
            """, (genre,)).fetchall()

        return [self._to_movie(row) for row in rows]

    # SEARCH MOVIES BY TITLE
    def search_movies(self, keyword):
        with self.connect() as conn:
            rows = conn.execute("""
                SELECT movie_id, title, genre, synopsis,
                       release_year, rating
                FROM movies
                WHERE title LIKE ?
                ORDER BY title COLLATE NOCASE
            """, (f"%{keyword}%",)).fetchall()

        return [self._to_movie(row) for row in rows]

    # 4. ADD A NEW MOVIE
    def add_movie(self, title, genre, synopsis, release_year, rating):
        with self.connect() as conn:
            cursor = conn.execute("""
                INSERT INTO movies
                (title, genre, synopsis, release_year, rating)
                VALUES (?, ?, ?, ?, ?)
            """, (title, genre, synopsis, release_year, rating))

            return cursor.lastrowid

    # 5. UPDATE A MOVIE
    def update_movie(self, movie_id, title, genre, synopsis,
                     release_year, rating):
        with self.connect() as conn:
            cursor = conn.execute("""
                UPDATE movies
                SET title = ?, genre = ?, synopsis = ?,
                    release_year = ?, rating = ?
                WHERE movie_id = ?
            """, (title, genre, synopsis, release_year,
                  rating, movie_id))

            return cursor.rowcount > 0

    # 6. DELETE A MOVIE
    def delete_movie(self, movie_id):
        with self.connect() as conn:
            cursor = conn.execute("""
                DELETE FROM movies
                WHERE movie_id = ?
            """, (movie_id,))

            return cursor.rowcount > 0


# TEST DATABASE
if __name__ == "__main__":
    db = MovieDatabase()

    movies = db.get_all_movies()

    print("Database connected successfully!")
    print("Total movies:", len(movies))

    print("\nMovies by genre:")

    genres = [
        "Action", "Comedy", "Drama", "Sci-Fi",
        "Horror", "Romance", "Animation", "Adventure"
    ]

    for genre in genres:
        genre_movies = db.get_movies_by_genre(genre)
        print(f"\n{genre}: {len(genre_movies)} movies")

        for movie in genre_movies:
            print(movie)
