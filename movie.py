from dataclasses import dataclass

@dataclass
class Movie:
    """Represents one movie record."""
    movie_id: int
    title: str
    genre: str
    synopsis: str
    release_year: int
    rating: float
