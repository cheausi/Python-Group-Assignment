import tkinter as tk
from tkinter import ttk, messagebox
from database import MovieDatabase

BG = "#10131C"
PANEL = "#1B2130"
PANEL_ALT = "#242C3D"
TEXT = "#F4F6FB"
MUTED = "#AAB3C5"
ACCENT = "#8B5CF6"
ACCENT_HOVER = "#7045D8"
ENTRY_BG = "#293247"

# 与 database.py 中的 8 个电影类型完全一致
GENRES = [
    "Action",
    "Comedy",
    "Drama",
    "Sci-Fi",
    "Horror",
    "Romance",
    "Animation",
    "Adventure",
]


class MovieApp:
    def __init__(self, root):
        self.root = root
        self.root.title("CineMatch | Movie Recommendation System")
        self.root.geometry("1100x720")
        self.root.minsize(900, 620)
        self.root.configure(bg=BG)

        self.current_movies = []
        self.search_results = []
        self.admin_selection = None

        self.configure_style()
        self.build_header()
        self.build_tabs()

        try:
            self.db = MovieDatabase()
            self.refresh_admin_table()
            self.show_all_movies()
        except Exception as error:
            self.db = None
            messagebox.showerror("Database Error", f"Failed to initialize database:\n{error}")

    def configure_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure(
            "TNotebook.Tab",
            background=PANEL,
            foreground=MUTED,
            padding=(18, 10),
            font=("Arial", 10, "bold"),
        )
        style.map(
            "TNotebook.Tab",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")],
        )
        style.configure(
            "Treeview",
            background=PANEL,
            foreground=TEXT,
            fieldbackground=PANEL,
            rowheight=30,
            borderwidth=0,
            font=("Arial", 10),
        )
        style.configure(
            "Treeview.Heading",
            background=PANEL_ALT,
            foreground=TEXT,
            font=("Arial", 10, "bold"),
            relief="flat",
        )
        style.map("Treeview", background=[("selected", ACCENT)])

    def button(self, parent, text, command, primary=False):
        color = ACCENT if primary else PANEL_ALT
        hover = ACCENT_HOVER if primary else "#35415A"
        return tk.Button(
            parent,
            text=text,
            command=command,
            bg=color,
            fg="white",
            activebackground=hover,
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=15,
            pady=9,
            font=("Arial", 10, "bold"),
            cursor="hand2",
        )

    def build_header(self):
        header = tk.Frame(self.root, bg=BG)
        header.pack(fill="x", padx=28, pady=(22, 16))
        tk.Label(
            header, text="CINEMATCH", bg=BG, fg=TEXT, font=("Arial", 25, "bold")
        ).pack(side="left")
        tk.Label(
            header,
            text="  FIND YOUR NEXT FAVOURITE MOVIE",
            bg=BG,
            fg=MUTED,
            font=("Arial", 9),
        ).pack(side="left", pady=(9, 0))

    def build_tabs(self):
        self.tabs = ttk.Notebook(self.root)
        self.tabs.pack(fill="both", expand=True, padx=28, pady=(0, 25))
        self.home_tab = tk.Frame(self.tabs, bg=BG)
        self.search_tab = tk.Frame(self.tabs, bg=BG)
        self.admin_tab = tk.Frame(self.tabs, bg=BG)
        self.tabs.add(self.home_tab, text="  HOME  ")
        self.tabs.add(self.search_tab, text="  SEARCH  ")
        self.tabs.add(self.admin_tab, text="  ADMIN  ")
        self.build_home()
        self.build_search()
        self.build_admin()

    def section_title(self, parent, title, subtitle):
        tk.Label(
            parent, text=title, bg=BG, fg=TEXT, font=("Arial", 18, "bold")
        ).pack(anchor="w", pady=(16, 3))
        tk.Label(
            parent, text=subtitle, bg=BG, fg=MUTED, font=("Arial", 10)
        ).pack(anchor="w", pady=(0, 14))

    def build_home(self):
        self.section_title(
            self.home_tab,
            "Discover movies",
            "Choose a genre or let CineMatch surprise you.",
        )
        controls = tk.Frame(self.home_tab, bg=BG)
        controls.pack(fill="x", pady=(0, 12))
        tk.Label(
            controls, text="GENRE", bg=BG, fg=MUTED, font=("Arial", 9, "bold")
        ).pack(side="left", padx=(0, 10))
        self.genre_var = tk.StringVar(value=GENRES[0])
        self.genre_combo = ttk.Combobox(
            controls,
            textvariable=self.genre_var,
            values=GENRES,
            state="readonly",
            width=22,
        )
        self.genre_combo.pack(side="left", padx=(0, 10), ipady=5)
        self.button(controls, "Recommend Movies", self.recommend_movies, True).pack(
            side="left"
        )
        self.button(controls, "Random Movie", self.random_movie).pack(
            side="left", padx=9
        )
        self.button(controls, "Show All", self.show_all_movies).pack(side="left")

        content = tk.Frame(self.home_tab, bg=BG)
        content.pack(fill="both", expand=True)
        left = tk.Frame(content, bg=PANEL, padx=12, pady=12)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        right = tk.Frame(content, bg=PANEL, padx=18, pady=18, width=340)
        right.pack(side="right", fill="both")
        right.pack_propagate(False)

        tk.Label(
            left, text="MOVIE RESULTS", bg=PANEL, fg=MUTED, font=("Arial", 9, "bold")
        ).pack(anchor="w", pady=(0, 9))
        self.home_list = tk.Listbox(
            left,
            bg=PANEL,
            fg=TEXT,
            selectbackground=ACCENT,
            selectforeground="white",
            relief="flat",
            bd=0,
            font=("Arial", 11),
            activestyle="none",
            highlightthickness=0,
        )
        self.home_list.pack(fill="both", expand=True)
        self.home_list.bind("<<ListboxSelect>>", self.home_selection_changed)

        tk.Label(
            right, text="MOVIE DETAILS", bg=PANEL, fg=MUTED, font=("Arial", 9, "bold")
        ).pack(anchor="w", pady=(0, 15))
        self.home_detail_title = tk.Label(
            right,
            text="Select a movie",
            bg=PANEL,
            fg=TEXT,
            font=("Arial", 17, "bold"),
            wraplength=290,
            justify="left",
        )
        self.home_detail_title.pack(anchor="w", pady=(0, 10))
        self.home_detail_meta = tk.Label(
            right,
            text="Movie information will appear here.",
            bg=PANEL,
            fg=ACCENT,
            font=("Arial", 10),
        )
        self.home_detail_meta.pack(anchor="w", pady=(0, 12))
        self.home_detail_synopsis = tk.Label(
            right,
            text="",
            bg=PANEL,
            fg=MUTED,
            font=("Arial", 10),
            wraplength=290,
            justify="left",
            anchor="nw",
        )
        self.home_detail_synopsis.pack(fill="both", expand=True, anchor="nw")

    def build_search(self):
        self.section_title(
            self.search_tab,
            "Search movies",
            "Find a movie by entering all or part of its title.",
        )
        controls = tk.Frame(self.search_tab, bg=BG)
        controls.pack(fill="x", pady=(0, 14))
        self.search_var = tk.StringVar()
        entry = tk.Entry(
            controls,
            textvariable=self.search_var,
            bg=ENTRY_BG,
            fg=TEXT,
            insertbackground=TEXT,
            relief="flat",
            font=("Arial", 11),
            width=45,
        )
        entry.pack(side="left", ipady=10, padx=(0, 10))
        entry.bind("<Return>", lambda event: self.search_movies())
        self.button(controls, "Search", self.search_movies, True).pack(side="left")
        self.button(controls, "Clear", self.clear_search).pack(side="left", padx=8)

        body = tk.Frame(self.search_tab, bg=PANEL, padx=12, pady=12)
        body.pack(fill="both", expand=True)
        self.search_list = tk.Listbox(
            body,
            bg=PANEL,
            fg=TEXT,
            selectbackground=ACCENT,
            selectforeground="white",
            relief="flat",
            font=("Arial", 11),
            activestyle="none",
            highlightthickness=0,
        )
        self.search_list.pack(fill="both", expand=True)
        self.search_list.bind("<<ListboxSelect>>", self.search_selection_changed)
        self.search_status = tk.Label(
            self.search_tab,
            text="Enter a movie title to begin.",
            bg=BG,
            fg=MUTED,
            font=("Arial", 9),
        )
        self.search_status.pack(anchor="w", pady=9)

    def build_admin(self):
        self.section_title(
            self.admin_tab,
            "Admin management",
            "Manage the movie records stored in the database.",
        )
        columns = ("id", "title", "genre", "year", "rating")
        self.admin_tree = ttk.Treeview(
            self.admin_tab, columns=columns, show="headings", height=12
        )
        headings = {
            "id": "ID",
            "title": "TITLE",
            "genre": "GENRE",
            "year": "YEAR",
            "rating": "RATING",
        }
        widths = {"id": 55, "title": 300, "genre": 180, "year": 100, "rating": 100}
        for col in columns:
            self.admin_tree.heading(col, text=headings[col])
            self.admin_tree.column(col, width=widths[col], anchor="w")
        self.admin_tree.pack(fill="both", expand=True)
        self.admin_tree.bind("<<TreeviewSelect>>", self.admin_row_selected)

        controls = tk.Frame(self.admin_tab, bg=BG)
        controls.pack(fill="x", pady=14)
        self.button(controls, "Add Movie", self.add_movie_dialog, True).pack(
            side="left"
        )
        self.button(controls, "Update Selected", self.update_movie_dialog).pack(
            side="left", padx=8
        )
        self.button(controls, "Delete Selected", self.delete_selected).pack(
            side="left"
        )
        self.button(controls, "Refresh", self.refresh_admin_table).pack(side="right")

    def show_movies_in_list(self, widget, movies):
        widget.delete(0, tk.END)
        for movie in movies:
            widget.insert(
                tk.END,
                f"{movie.title}  ({movie.release_year})  •  {movie.genre}  •  ★ {movie.rating:.1f}",
            )

    def show_all_movies(self):
        if not self.db:
            return
        try:
            self.current_movies = self.db.get_all_movies()
            self.show_movies_in_list(self.home_list, self.current_movies)
            self.home_detail_title.config(text="All movies")
            self.home_detail_meta.config(
                text=f"{len(self.current_movies)} movies in the database"
            )
            self.home_detail_synopsis.config(
                text="Select a movie from the list to view its details."
            )
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def recommend_movies(self):
        if not self.db:
            return
        genre = self.genre_var.get().strip()
        if not genre:
            messagebox.showwarning("Genre required", "Please select a genre.")
            return
        try:
            # 直接调用 MovieDatabase.get_movies_by_genre（已按 rating DESC 排序）
            self.current_movies = self.db.get_movies_by_genre(genre)
            self.show_movies_in_list(self.home_list, self.current_movies)
            self.home_detail_title.config(text=f"{genre} movies")
            self.home_detail_meta.config(
                text=f"{len(self.current_movies)} recommendation(s)"
            )
            if self.current_movies:
                self.home_detail_synopsis.config(
                    text="Select a movie from the results to read its synopsis."
                )
            else:
                self.home_detail_synopsis.config(
                    text=f"No movies found for genre '{genre}'."
                )
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def display_home_details(self, movie):
        if not movie:
            return
        self.home_detail_title.config(text=movie.title)
        self.home_detail_meta.config(
            text=f"{movie.genre}  •  {movie.release_year}  •  ★ {movie.rating:.1f}/10"
        )
        self.home_detail_synopsis.config(text=movie.synopsis)

    def home_selection_changed(self, event=None):
        selection = self.home_list.curselection()
        if selection and selection[0] < len(self.current_movies):
            self.display_home_details(self.current_movies[selection[0]])

    def random_movie(self):
        if not self.db:
            return
        import random

        try:
            movies = self.db.get_all_movies()
            if not movies:
                messagebox.showinfo("No movies", "There are no movies in the database.")
                return
            movie = random.choice(movies)
            self.current_movies = [movie]
            self.show_movies_in_list(self.home_list, self.current_movies)
            self.home_list.selection_set(0)
            self.display_home_details(movie)
            self.tabs.select(self.home_tab)
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def search_movies(self):
        if not self.db:
            return
        keyword = self.search_var.get().strip()
        if not keyword:
            messagebox.showwarning("Search required", "Please enter a movie title.")
            return
        try:
            # 对接 MovieDatabase.search_movies(keyword)
            self.search_results = self.db.search_movies(keyword)
            self.show_movies_in_list(self.search_list, self.search_results)
            if self.search_results:
                self.search_status.config(
                    text=f"{len(self.search_results)} result(s) found."
                )
            else:
                self.search_status.config(
                    text="No matching movies found. Try another title."
                )
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def clear_search(self):
        self.search_var.set("")
        self.search_list.delete(0, tk.END)
        self.search_status.config(text="Enter a movie title to begin.")

    def search_selection_changed(self, event=None):
        selection = self.search_list.curselection()
        if selection and selection[0] < len(self.search_results):
            movie = self.search_results[selection[0]]
            messagebox.showinfo(
                movie.title,
                f"{movie.title} ({movie.release_year})\n"
                f"Genre: {movie.genre}\nRating: {movie.rating:.1f}/10\n\n"
                f"{movie.synopsis}",
            )

    def refresh_admin_table(self):
        if not self.db or not hasattr(self, "admin_tree"):
            return
        try:
            for item in self.admin_tree.get_children():
                self.admin_tree.delete(item)
            for movie in self.db.get_all_movies():
                self.admin_tree.insert(
                    "",
                    tk.END,
                    iid=str(movie.movie_id),
                    values=(
                        movie.movie_id,
                        movie.title,
                        movie.genre,
                        movie.release_year,
                        f"{movie.rating:.1f}",
                    ),
                )
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def admin_row_selected(self, event=None):
        selected = self.admin_tree.selection()
        self.admin_selection = int(selected[0]) if selected else None

    def movie_form(self, title, initial=None):
        dialog = tk.Toplevel(self.root)
        dialog.title(title)
        dialog.configure(bg=BG)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        fields = {}
        labels = ["Title", "Genre", "Synopsis", "Release year", "Rating (0-10)"]
        initial_genre = initial.genre if initial and initial.genre in GENRES else GENRES[0]
        values = [
            initial.title if initial else "",
            initial_genre,
            initial.synopsis if initial else "",
            str(initial.release_year) if initial else "",
            str(initial.rating) if initial else "",
        ]
        for i, (label, value) in enumerate(zip(labels, values)):
            tk.Label(
                dialog, text=label, bg=BG, fg=TEXT, font=("Arial", 10, "bold")
            ).grid(row=i, column=0, sticky="w", padx=16, pady=9)
            if label == "Genre":
                widget = ttk.Combobox(
                    dialog, values=GENRES, state="readonly", width=35
                )
                widget.set(value)
            elif label == "Synopsis":
                widget = tk.Text(
                    dialog,
                    width=38,
                    height=5,
                    bg=ENTRY_BG,
                    fg=TEXT,
                    insertbackground=TEXT,
                    relief="flat",
                    font=("Arial", 10),
                )
                widget.insert("1.0", value)
            else:
                widget = tk.Entry(
                    dialog,
                    width=40,
                    bg=ENTRY_BG,
                    fg=TEXT,
                    insertbackground=TEXT,
                    relief="flat",
                )
                widget.insert(0, value)
            widget.grid(
                row=i, column=1, padx=16, pady=9, ipady=5 if label != "Synopsis" else 0
            )
            fields[label] = widget

        def save():
            if not self.db:
                return
            movie_title = fields["Title"].get().strip()
            genre = fields["Genre"].get().strip()
            synopsis = fields["Synopsis"].get("1.0", tk.END).strip()
            try:
                year_raw = fields["Release year"].get().strip()
                rating_raw = fields["Rating (0-10)"].get().strip()
                if not movie_title or not synopsis or not genre or not year_raw or not rating_raw:
                    raise ValueError("Please complete all fields.")
                year = int(year_raw)
                rating = float(rating_raw)
                if year < 1888 or year > 2100:
                    raise ValueError("Enter a valid release year.")
                if not 0 <= rating <= 10:
                    raise ValueError("Rating must be between 0 and 10.")
            except ValueError as error:
                messagebox.showerror("Invalid information", str(error), parent=dialog)
                return

            data = (movie_title, genre, synopsis, year, rating)
            try:
                if initial:
                    self.db.update_movie(initial.movie_id, *data)
                else:
                    self.db.add_movie(*data)
            except Exception as error:
                messagebox.showerror("Database error", str(error), parent=dialog)
                return
            dialog.destroy()
            self.refresh_admin_table()
            self.show_all_movies()
            messagebox.showinfo("Success", "Movie record saved successfully.")

        buttons = tk.Frame(dialog, bg=BG)
        buttons.grid(row=len(labels), column=0, columnspan=2, pady=15)
        self.button(buttons, "Save", save, True).pack(side="left", padx=5)
        self.button(buttons, "Cancel", dialog.destroy).pack(side="left", padx=5)

    def add_movie_dialog(self):
        self.movie_form("Add a new movie")

    def update_movie_dialog(self):
        if not self.db:
            return
        if not self.admin_selection:
            messagebox.showwarning("Select a movie", "Please select a movie to update.")
            return
        try:
            movie = self.db.get_movie(self.admin_selection)
            if movie:
                self.movie_form("Update movie", movie)
        except Exception as error:
            messagebox.showerror("Database Error", str(error))

    def delete_selected(self):
        if not self.db:
            return
        if not self.admin_selection:
            messagebox.showwarning("Select a movie", "Please select a movie to delete.")
            return
        try:
            movie = self.db.get_movie(self.admin_selection)
            if movie and messagebox.askyesno(
                "Confirm deletion", f"Delete '{movie.title}' from the database?"
            ):
                self.db.delete_movie(int(movie.movie_id))
                self.admin_selection = None
                self.refresh_admin_table()
                self.show_all_movies()
                messagebox.showinfo("Deleted", "Movie record deleted successfully.")
        except Exception as error:
            messagebox.showerror("Database Error", str(error))


def run_app():
    root = tk.Tk()
    MovieApp(root)
    root.mainloop()