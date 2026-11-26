# CineMatch – Python Movie Recommendation System

## Requirements
- Python 3.9 or later
- Tkinter (normally included with Python)
- SQLite (included with Python's standard library)

No third-party packages are required.

## Run the application
1. Extract the project folder.
2. Open the folder in VS Code.
3. Open the terminal in that folder.
4. Run:

   python main.py

   On some macOS/Linux installations, use:

   python3 main.py

The `movies.db` database is created automatically the first time the program runs.
Sample movie records are inserted only when the database is empty.

## Project files
- `main.py`: application entry point
- `gui.py`: Tkinter graphical user interface
- `database.py`: SQLite table creation and CRUD operations
- `recommendation.py`: genre recommendations, title search and random selection
- `movie.py`: Movie class (dataclass)
- `movies.db`: generated database file

## Notes
- The Admin tab is a demonstration CRUD interface, not a password-protected production admin system.
- Sample titles and ratings are provided for demonstration and can be edited by the group.
- Keep all Python files in the same folder when running the application.
