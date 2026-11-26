import random

class MovieRecommender:
    """Provides genre recommendations, title search and random picks."""

    def __init__(self, database):
        self.database = database

    def recommend_by_genre(self, genre):
        return self.database.get_movies_by_genre(genre)

    def search_by_title(self, keyword):
        return self.database.search_movies(keyword.strip())

    def pick_random_movie(self):
        movies = self.database.get_all_movies()
        return random.choice(movies) if movies else None
