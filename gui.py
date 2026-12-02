import random
import tkinter as tk
from tkinter import ttk, messagebox
from database import MovieDatabase

BG_WINDOW = "#0B0F19"
BG_SIDEBAR = "#111726"
BG_CARD = "#161E31"
BG_ROW = "#1B2438"
BG_ROW_SEL = "#251E46"
BG_BANNER = "#2E1065"
BG_INPUT = "#1E293B"
BORDER_COLOR = "#26334D"

ACCENT = "#7C3AED"
ACCENT_HOVER = "#6D28D9"
ACCENT_SOFT = "#C4B5FD"
BANNER_SUB = "#A78BFA"
PILL_BG = "#35245C"
PILL_FG = "#C4B5FD"
PILL_HOVER = "#5B3B91"
LAVENDER_BG = "#8B6FE8"
LAVENDER_FG = "#24143F"
PURPLE_BUTTON_BG = "#4C1D95"
PURPLE_BUTTON_HOVER = "#6D28D9"
GOLD = "#F59E0B"
GOLD_BG = "#292114"
EMERALD = "#10B981"
EXPORT_BG = "#065F46"
EXPORT_FG = "#A7F3D0"
DANGER_BG = "#7F1D1D"
DANGER_FG = "#FECACA"

TEXT_MAIN = "#F8FAFC"
TEXT_MUTED = "#94A3B8"

GENRES = [
    "All",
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
    """CineMatch Studio GUI matching the visual layout and SQLite movie data."""

    def __init__(self, root):
        self.root = root
        self.root.title("CineMatch Studio — Interactive Movie Recommendation System")
        self.root.geometry("1200x780")
        self.root.minsize(1020, 680)
        self.root.configure(bg=BG_WINDOW)

        self.db = None
        self.current_movies = []
        self.search_results = []
        self.watchlist = []
        self.selected_movie = None
        self.admin_selection = None
        self.selected_genre = "All"

        self.nav_items = {}
        self.genre_pills = {}

        self._setup_styles()
        self._build_shell()

        try:
            self.db = MovieDatabase()
            self.refresh_stats()
            self.select_genre("All")
            self.refresh_admin_table()
        except Exception as err:
            messagebox.showerror("Database Error", f"Failed to load movie database:\n{err}")

    def _setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Cine.Treeview",
            background=BG_CARD,
            foreground=TEXT_MAIN,
            fieldbackground=BG_CARD,
            rowheight=34,
            borderwidth=0,
            font=("Segoe UI", 10),
        )
        style.configure(
            "Cine.Treeview.Heading",
            background=BG_INPUT,
            foreground=TEXT_MAIN,
            font=("Segoe UI", 10, "bold"),
            relief="flat",
            padding=(8, 8),
        )
        style.map(
            "Cine.Treeview",
            background=[("selected", ACCENT)],
            foreground=[("selected", "white")],
        )

    def _make_btn(self, parent, text, command, bg=BG_ROW, fg=TEXT_MAIN,
                  hover=None, padx=14, pady=8, font=("Segoe UI", 10, "bold")):
        hover_color = hover or (ACCENT_HOVER if bg == ACCENT else "#28354E")
        # A Label styled as a button avoids macOS Aqua's white native button
        # appearance, which can override Tkinter button background colours.
        btn = tk.Label(
            parent,
            text=text,
            bg=bg,
            fg=fg,
            relief="flat",
            bd=0,
            padx=padx,
            pady=pady,
            font=font,
            cursor="hand2",
        )
        btn.bind("<Enter>", lambda _e: btn.config(bg=hover_color))
        btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
        btn.bind("<Button-1>", lambda _e: command())
        return btn

    def _build_shell(self):
        # 左侧边栏
        sidebar = tk.Frame(self.root, bg=BG_SIDEBAR, width=225)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        # 右侧主内容区
        content_wrap = tk.Frame(self.root, bg=BG_WINDOW)
        content_wrap.pack(side="right", fill="both", expand=True)

        self._build_sidebar(sidebar)

        self.views = {
            "discover": tk.Frame(content_wrap, bg=BG_WINDOW),
            "search": tk.Frame(content_wrap, bg=BG_WINDOW),
            "admin": tk.Frame(content_wrap, bg=BG_WINDOW),
        }
        self._build_discover_view(self.views["discover"])
        self._build_search_view(self.views["search"])
        self._build_admin_view(self.views["admin"])

        self.switch_view("discover")

    def _build_sidebar(self, parent):
        # 品牌标识
        brand = tk.Frame(parent, bg=BG_SIDEBAR)
        brand.pack(fill="x", padx=18, pady=(26, 26))

        tk.Label(
            brand,
            text="CM",
            bg=ACCENT,
            fg="white",
            font=("Segoe UI", 12, "bold"),
            width=3,
            pady=6,
        ).pack(side="left")

        brand_text = tk.Frame(brand, bg=BG_SIDEBAR)
        brand_text.pack(side="left", padx=(10, 0))
        tk.Label(
            brand_text, text="CINEMATCH", bg=BG_SIDEBAR, fg=TEXT_MAIN,
            font=("Segoe UI", 14, "bold")
        ).pack(anchor="w")
        tk.Label(
            brand_text, text="Smart Discovery", bg=BG_SIDEBAR, fg=ACCENT_SOFT,
            font=("Segoe UI", 9)
        ).pack(anchor="w")

        # 导航菜单
        menus = [
            ("discover", "Discover & Recommend"),
            ("search", "Search Catalog"),
            ("admin", "Admin Database (CRUD)"),
        ]
        for key, label in menus:
            # Custom clickable Label prevents native OS button styling from
            # forcing the sidebar navigation backgrounds to white.
            btn = tk.Label(
                parent,
                text=label,
                bg=BG_SIDEBAR,
                fg=TEXT_MUTED,
                relief="flat",
                bd=0,
                anchor="w",
                padx=16,
                pady=11,
                font=("Segoe UI", 10, "bold"),
                cursor="hand2",
            )
            btn.bind("<Enter>", lambda _e, w=btn, k=key: w.config(
                bg=ACCENT_HOVER if self.current_view != k else ACCENT
            ))
            btn.bind("<Leave>", lambda _e, w=btn, k=key: w.config(
                bg=ACCENT if self.current_view == k else BG_SIDEBAR
            ))
            btn.bind("<Button-1>", lambda _e, k=key: self.switch_view(k))
            btn.pack(fill="x", padx=14, pady=4)
            self.nav_items[key] = btn

        # 底部数据库统计卡片
        stats = tk.Frame(
            parent,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=14,
            pady=14,
        )
        stats.pack(side="bottom", fill="x", padx=14, pady=18)

        tk.Label(
            stats, text="DATABASE STATS", bg=BG_CARD, fg=ACCENT_SOFT,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", pady=(0, 8))

        self.lbl_total_movies = tk.Label(
            stats, text="Total Movies:  --", bg=BG_CARD, fg=TEXT_MAIN,
            font=("Segoe UI", 10, "bold")
        )
        self.lbl_total_movies.pack(anchor="w", pady=2)

        self.lbl_total_genres = tk.Label(
            stats, text="Genres:  8 Categories", bg=BG_CARD, fg=TEXT_MUTED,
            font=("Segoe UI", 9)
        )
        self.lbl_total_genres.pack(anchor="w", pady=2)

        self.lbl_editor_picks = tk.Label(
            stats, text="Editor's Picks:  --", bg=BG_CARD, fg=GOLD,
            font=("Segoe UI", 9, "bold")
        )
        self.lbl_editor_picks.pack(anchor="w", pady=(2, 10))

        tk.Label(
            stats,
            text="SQLite Connected",
            bg=BG_INPUT,
            fg=EMERALD,
            font=("Segoe UI", 9, "bold"),
            pady=5,
        ).pack(fill="x")

    def switch_view(self, view_key):
        self.current_view = view_key
        for key, frame in self.views.items():
            if key == view_key:
                frame.pack(fill="both", expand=True, padx=26, pady=22)
                self.nav_items[key].config(bg=ACCENT, fg="white")
            else:
                frame.pack_forget()
                self.nav_items[key].config(bg=BG_SIDEBAR, fg=TEXT_MUTED)
        if view_key == "admin":
            self.refresh_admin_table()

    def refresh_stats(self):
        if not self.db:
            return
        movies = self.db.get_all_movies()
        picks = sum(1 for m in movies if m.rating >= 8.5)
        genres_count = len({m.genre for m in movies})
        self.lbl_total_movies.config(text=f"Total Movies:  {len(movies)}")
        self.lbl_total_genres.config(text=f"Genres:  {genres_count} Categories")
        self.lbl_editor_picks.config(text=f"Editor's Picks:  {picks}")

    
    def _build_discover_view(self, parent):
        tk.Label(
            parent, text="Discover Movies", bg=BG_WINDOW, fg=TEXT_MAIN,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w")
        tk.Label(
            parent,
            text="Filter by genre, explore top-rated Editor's Picks, or export your watchlist.",
            bg=BG_WINDOW, fg=TEXT_MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(2, 14))

        # 类型药丸栏
        pills = tk.Frame(parent, bg=BG_WINDOW)
        pills.pack(fill="x", pady=(0, 12))
        for g in GENRES:
            # Use a Label for reliable custom banner backgrounds on macOS.
            pill = tk.Label(
                pills,
                text=g,
                bg=PILL_BG,
                fg=TEXT_MUTED,
                relief="flat",
                bd=0,
                padx=12,
                pady=6,
                font=("Segoe UI", 9, "bold"),
                cursor="hand2",
            )
            pill.bind("<Enter>", lambda _e, w=pill: w.config(bg=PILL_HOVER))
            pill.bind("<Leave>", lambda _e, w=pill, genre=g: w.config(
                bg=ACCENT if self.selected_genre == genre else PILL_BG
            ))
            pill.bind("<Button-1>", lambda _e, genre=g: self.select_genre(genre))
            pill.pack(side="left", padx=(0, 7))
            self.genre_pills[g] = pill

        # 操作按钮行
        actions = tk.Frame(parent, bg=BG_WINDOW)
        actions.pack(fill="x", pady=(0, 14))

        self._make_btn(
            actions, "Recommend", lambda: self.select_genre(self.selected_genre),
            bg=ACCENT, fg="white"
        ).pack(side="left")
        self._make_btn(
            actions, "Surprise Me", self.surprise_movie,
            bg=LAVENDER_BG, fg=TEXT_MAIN, hover="#A78BFA"
        ).pack(side="left", padx=9)
        self._make_btn(
            actions, "Export Watchlist (.txt)", self.export_watchlist,
            bg=PURPLE_BUTTON_BG, fg=EXPORT_FG, hover=PURPLE_BUTTON_HOVER
        ).pack(side="left")

        self.lbl_showing = tk.Label(
            actions, text="", bg=BG_WINDOW, fg=TEXT_MUTED, font=("Segoe UI", 9)
        )
        self.lbl_showing.pack(side="right", pady=6)

        # 左右双栏：推荐结果列表 + 右侧电影详情卡
        split = tk.Frame(parent, bg=BG_WINDOW)
        split.pack(fill="both", expand=True)

        left_panel = tk.Frame(
            split,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=14,
            pady=14,
        )
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 14))

        tk.Label(
            left_panel, text="RECOMMENDED RESULTS", bg=BG_CARD, fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 8))

        self.results_listbox = tk.Listbox(
            left_panel,
            bg=BG_CARD,
            fg=TEXT_MAIN,
            selectbackground=ACCENT,
            selectforeground="white",
            relief="flat",
            bd=0,
            font=("Segoe UI", 11),
            activestyle="none",
            highlightthickness=0,
        )
        self.results_listbox.pack(fill="both", expand=True)
        self.results_listbox.bind("<<ListboxSelect>>", self._on_result_selected)

        right_panel = tk.Frame(
            split,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            width=360,
            padx=16,
            pady=16,
        )
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)

    
        banner = tk.Frame(right_panel, bg=BG_BANNER, padx=16, pady=16)
        banner.pack(fill="x", pady=(0, 12))

        self.lbl_detail_badge = tk.Label(
            banner, text="EDITOR'S PICK", bg=ACCENT, fg="white",
            font=("Segoe UI", 8, "bold"), padx=8, pady=3
        )
        self.lbl_detail_badge.pack(anchor="w", pady=(0, 18))

        self.lbl_detail_title = tk.Label(
            banner, text="Select a Movie", bg=BG_BANNER, fg="white",
            font=("Segoe UI", 17, "bold"), wraplength=300, justify="left"
        )
        self.lbl_detail_title.pack(anchor="w")

        self.lbl_detail_meta = tk.Label(
            banner, text="Year  •  Genre", bg=BG_BANNER, fg=BANNER_SUB,
            font=("Segoe UI", 9)
        )
        self.lbl_detail_meta.pack(anchor="w", pady=(4, 0))

        rating_bar = tk.Frame(right_panel, bg=BG_SIDEBAR, padx=14, pady=10)
        rating_bar.pack(fill="x", pady=(0, 14))
        self.lbl_detail_rating = tk.Label(
            rating_bar, text="IMDb Rating:  ★ -- / 10", bg=BG_SIDEBAR,
            fg=GOLD, font=("Segoe UI", 10, "bold")
        )
        self.lbl_detail_rating.pack(anchor="w")

        tk.Label(
            right_panel, text="SYNOPSIS", bg=BG_CARD, fg=ACCENT_SOFT,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 6))

        self.lbl_detail_synopsis = tk.Label(
            right_panel,
            text="Select a movie from the list to view its synopsis.",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 10),
            wraplength=320,
            justify="left",
            anchor="nw",
        )
        self.lbl_detail_synopsis.pack(fill="both", expand=True, anchor="nw")

        self._make_btn(
            right_panel,
            "+ Add Selected to Watchlist",
            self.add_selected_to_watchlist,
            bg=ACCENT,
            fg="white",
            pady=10,
        ).pack(fill="x", side="bottom")

    def select_genre(self, genre):
        self.selected_genre = genre
        for g, pill in self.genre_pills.items():
            if g == genre:
                pill.config(bg=ACCENT, fg="white")
            else:
                pill.config(bg=PILL_BG, fg=TEXT_MUTED)

        if not self.db:
            return
        try:
            if genre == "All":
                self.current_movies = self.db.get_all_movies()
            else:
                self.current_movies = self.db.get_movies_by_genre(genre)

            self._fill_listbox(self.results_listbox, self.current_movies)
            label_genre = "All" if genre == "All" else genre
            self.lbl_showing.config(
                text=f"Showing {len(self.current_movies)} {label_genre} movies"
            )
            if self.current_movies:
                self.results_listbox.selection_set(0)
                self._show_details(self.current_movies[0])
        except Exception as err:
            messagebox.showerror("Database Error", str(err))

    def _fill_listbox(self, listbox, movies):
        listbox.delete(0, tk.END)
        for m in movies:
            pick = "  [EDITOR'S PICK]" if m.rating >= 8.5 else ""
            listbox.insert(
                tk.END,
                f"  {m.title}   •   {m.release_year} • {m.genre}{pick}   •   ★ {m.rating:.1f}"
            )

    def _show_details(self, movie):
        if not movie:
            return
        self.selected_movie = movie
        is_pick = movie.rating >= 8.5
        self.lbl_detail_badge.config(
            text="EDITOR'S PICK" if is_pick else movie.genre.upper(),
            bg=ACCENT if is_pick else "#4C1D95",
        )
        self.lbl_detail_title.config(text=movie.title.upper() if is_pick else movie.title)
        self.lbl_detail_meta.config(text=f"{movie.release_year}  •  {movie.genre}")
        self.lbl_detail_rating.config(text=f"IMDb Rating:  ★ {movie.rating:.1f} / 10")
        self.lbl_detail_synopsis.config(text=movie.synopsis)

    def _on_result_selected(self, _event=None):
        sel = self.results_listbox.curselection()
        if sel and sel[0] < len(self.current_movies):
            self._show_details(self.current_movies[sel[0]])

    def surprise_movie(self):
        if not self.db:
            return
        movies = self.db.get_all_movies()
        if not movies:
            messagebox.showinfo("No Movies", "Database has no movies.")
            return
        pick = random.choice(movies)
        self.current_movies = [pick]
        self._fill_listbox(self.results_listbox, self.current_movies)
        self.results_listbox.selection_set(0)
        self._show_details(pick)
        self.lbl_showing.config(text="Random pick from database")

    def add_selected_to_watchlist(self):
        """Add the currently selected movie to the in-memory watchlist."""
        movie = getattr(self, "selected_movie", None)
        if not movie:
            messagebox.showwarning("Select Movie", "Please select a movie first.")
            return

        if any(item.movie_id == movie.movie_id for item in self.watchlist):
            messagebox.showinfo(
                "Already Added",
                f"'{movie.title}' is already in your watchlist."
            )
            return

        self.watchlist.append(movie)
        messagebox.showinfo(
            "Added to Watchlist",
            f"'{movie.title}' has been added to your watchlist."
        )

    def export_watchlist(self):
        if not self.watchlist:
            messagebox.showwarning(
                "Empty Watchlist",
                "Your watchlist is empty. Add some movies before exporting."
            )
            return

        filename = "watchlist.txt"
        try:
            with open(filename, "w", encoding="utf-8") as file:
                file.write("=== CINEMATCH WATCHLIST ===\n\n")
                for m in self.watchlist:
                    file.write(
                        f"{m.title} ({m.release_year}) | {m.genre} | Rating: {m.rating:.1f}\n"
                    )
        except Exception as err:
            messagebox.showerror("Export Error", f"Failed to write file:\n{err}")
        else:
            messagebox.showinfo(
                "Exported",
                f"Saved {len(self.watchlist)} movie(s) to '{filename}'."
            )

    def _build_search_view(self, parent):
        tk.Label(
            parent, text="Search Catalog", bg=BG_WINDOW, fg=TEXT_MAIN,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w")
        tk.Label(
            parent,
            text="Find a movie by entering full or partial title keywords.",
            bg=BG_WINDOW, fg=TEXT_MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(2, 14))

        bar = tk.Frame(parent, bg=BG_WINDOW)
        bar.pack(fill="x", pady=(0, 14))

        self.search_query = tk.StringVar()
        entry = tk.Entry(
            bar,
            textvariable=self.search_query,
            bg=BG_INPUT,
            fg=TEXT_MAIN,
            insertbackground=TEXT_MAIN,
            relief="flat",
            font=("Segoe UI", 11),
            width=45,
        )
        entry.pack(side="left", ipady=9, padx=(0, 10))
        entry.bind("<Return>", lambda _e: self.do_search())

        self._make_btn(bar, "Search", self.do_search, bg=ACCENT, fg="white").pack(side="left")
        self._make_btn(bar, "Clear", self.clear_search).pack(side="left", padx=8)
        self._make_btn(
            bar, "Export Watchlist (.txt)", self.export_watchlist,
            bg=PURPLE_BUTTON_BG, fg=EXPORT_FG, hover=PURPLE_BUTTON_HOVER
        ).pack(side="left", padx=(4, 0))

        # Search results and movie details use the same two-column layout
        # as the Discover page. Selecting a result updates the detail panel.
        split = tk.Frame(parent, bg=BG_WINDOW)
        split.pack(fill="both", expand=True)

        left_panel = tk.Frame(
            split,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=14,
            pady=14,
        )
        left_panel.pack(side="left", fill="both", expand=True, padx=(0, 14))

        tk.Label(
            left_panel, text="SEARCH RESULTS", bg=BG_CARD, fg=TEXT_MUTED,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 8))

        self.search_listbox = tk.Listbox(
            left_panel,
            bg=BG_CARD,
            fg=TEXT_MAIN,
            selectbackground=ACCENT,
            selectforeground="white",
            relief="flat",
            bd=0,
            font=("Segoe UI", 11),
            activestyle="none",
            highlightthickness=0,
        )
        self.search_listbox.pack(fill="both", expand=True)
        self.search_listbox.bind("<<ListboxSelect>>", self._on_search_selected)

        right_panel = tk.Frame(
            split,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            width=360,
            padx=16,
            pady=16,
        )
        right_panel.pack(side="right", fill="y")
        right_panel.pack_propagate(False)

        banner = tk.Frame(right_panel, bg=BG_BANNER, padx=16, pady=16)
        banner.pack(fill="x", pady=(0, 12))

        self.lbl_search_detail_badge = tk.Label(
            banner, text="MOVIE DETAILS", bg=ACCENT, fg="white",
            font=("Segoe UI", 8, "bold"), padx=8, pady=3
        )
        self.lbl_search_detail_badge.pack(anchor="w", pady=(0, 18))

        self.lbl_search_detail_title = tk.Label(
            banner, text="Select a Movie", bg=BG_BANNER, fg="white",
            font=("Segoe UI", 17, "bold"), wraplength=300, justify="left"
        )
        self.lbl_search_detail_title.pack(anchor="w")

        self.lbl_search_detail_meta = tk.Label(
            banner, text="Year  •  Genre", bg=BG_BANNER, fg=BANNER_SUB,
            font=("Segoe UI", 9)
        )
        self.lbl_search_detail_meta.pack(anchor="w", pady=(4, 0))

        rating_bar = tk.Frame(right_panel, bg=BG_SIDEBAR, padx=14, pady=10)
        rating_bar.pack(fill="x", pady=(0, 14))
        self.lbl_search_detail_rating = tk.Label(
            rating_bar, text="IMDb Rating:  ★ -- / 10", bg=BG_SIDEBAR,
            fg=GOLD, font=("Segoe UI", 10, "bold")
        )
        self.lbl_search_detail_rating.pack(anchor="w")

        tk.Label(
            right_panel, text="SYNOPSIS", bg=BG_CARD, fg=ACCENT_SOFT,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", pady=(0, 6))

        self.lbl_search_detail_synopsis = tk.Label(
            right_panel,
            text="Select a movie from the search results to view its synopsis.",
            bg=BG_CARD,
            fg=TEXT_MAIN,
            font=("Segoe UI", 10),
            wraplength=320,
            justify="left",
            anchor="nw",
        )
        self.lbl_search_detail_synopsis.pack(fill="both", expand=True, anchor="nw")

        self._make_btn(
            right_panel,
            "+ Add to Watchlist",
            self.add_selected_to_watchlist,
            bg=ACCENT,
            fg="white",
            pady=10,
        ).pack(fill="x", side="bottom")

        self.lbl_search_status = tk.Label(
            parent, text="Enter a movie title to begin.", bg=BG_WINDOW,
            fg=TEXT_MUTED, font=("Segoe UI", 9)
        )
        self.lbl_search_status.pack(anchor="w", pady=(8, 0))

    def do_search(self):
        if not self.db:
            return
        keyword = self.search_query.get().strip()
        if not keyword:
            messagebox.showwarning("Input Required", "Please enter a movie title.")
            return
        try:
            self.search_results = self.db.search_movies(keyword)
            self._fill_listbox(self.search_listbox, self.search_results)
            self.selected_movie = None
            self._reset_search_details()

            if self.search_results:
                self.lbl_search_status.config(
                    text=f"Found {len(self.search_results)} matching movie(s). Select one to view details."
                )
                self.search_listbox.selection_set(0)
                self._show_search_details(self.search_results[0])
            else:
                self.lbl_search_status.config(text="No matching movies found.")
        except Exception as err:
            messagebox.showerror("Search Error", str(err))

    def _reset_search_details(self):
        self.lbl_search_detail_badge.config(text="MOVIE DETAILS", bg=ACCENT)
        self.lbl_search_detail_title.config(text="Select a Movie")
        self.lbl_search_detail_meta.config(text="Year  •  Genre")
        self.lbl_search_detail_rating.config(text="IMDb Rating:  ★ -- / 10")
        self.lbl_search_detail_synopsis.config(
            text="Select a movie from the search results to view its synopsis."
        )

    def _show_search_details(self, movie):
        if not movie:
            return
        self.selected_movie = movie
        is_pick = movie.rating >= 8.5
        self.lbl_search_detail_badge.config(
            text="EDITOR'S PICK" if is_pick else movie.genre.upper(),
            bg=ACCENT if is_pick else "#4C1D95",
        )
        self.lbl_search_detail_title.config(
            text=movie.title.upper() if is_pick else movie.title
        )
        self.lbl_search_detail_meta.config(
            text=f"{movie.release_year}  •  {movie.genre}"
        )
        self.lbl_search_detail_rating.config(
            text=f"IMDb Rating:  ★ {movie.rating:.1f} / 10"
        )
        self.lbl_search_detail_synopsis.config(text=movie.synopsis)

    def clear_search(self):
        self.search_query.set("")
        self.search_listbox.delete(0, tk.END)
        self.search_results = []
        self.selected_movie = None
        self._reset_search_details()
        self.lbl_search_status.config(text="Enter a movie title to begin.")

    def _on_search_selected(self, _event=None):
        sel = self.search_listbox.curselection()
        if sel and sel[0] < len(self.search_results):
            self._show_search_details(self.search_results[sel[0]])

    def _build_admin_view(self, parent):
        tk.Label(
            parent, text="Admin Database (CRUD)", bg=BG_WINDOW, fg=TEXT_MAIN,
            font=("Segoe UI", 21, "bold")
        ).pack(anchor="w")
        tk.Label(
            parent,
            text="Add, update, or delete movie records in the SQLite database.",
            bg=BG_WINDOW, fg=TEXT_MUTED, font=("Segoe UI", 10)
        ).pack(anchor="w", pady=(2, 14))

        table_box = tk.Frame(
            parent,
            bg=BG_CARD,
            highlightbackground=BORDER_COLOR,
            highlightthickness=1,
            padx=10,
            pady=10,
        )
        table_box.pack(fill="both", expand=True)

        columns = ("id", "title", "genre", "year", "rating")
        self.tree = ttk.Treeview(
            table_box, columns=columns, show="headings", style="Cine.Treeview"
        )
        headers = {
            "id": "ID",
            "title": "TITLE",
            "genre": "GENRE",
            "year": "YEAR",
            "rating": "RATING",
        }
        widths = {"id": 60, "title": 340, "genre": 160, "year": 100, "rating": 100}
        for col in columns:
            self.tree.heading(col, text=headers[col])
            self.tree.column(col, width=widths[col], anchor="w")

        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_selected)

        btns = tk.Frame(parent, bg=BG_WINDOW)
        btns.pack(fill="x", pady=(14, 0))

        self._make_btn(btns, "Add Movie", self.open_add_form, bg=ACCENT, fg="white").pack(side="left")
        self._make_btn(btns, "Update Selected", self.open_update_form).pack(side="left", padx=8)
        self._make_btn(
            btns, "Delete Selected", self.delete_movie,
            bg=DANGER_BG, fg=DANGER_FG, hover="#DC2626"
        ).pack(side="left")
        self._make_btn(btns, "Refresh", self.refresh_admin_table).pack(side="right")

    def refresh_admin_table(self):
        if not self.db or not hasattr(self, "tree"):
            return
        for row in self.tree.get_children():
            self.tree.delete(row)
        for m in self.db.get_all_movies():
            self.tree.insert(
                "",
                tk.END,
                iid=str(m.movie_id),
                values=(m.movie_id, m.title, m.genre, m.release_year, f"★ {m.rating:.1f}"),
            )
        self.refresh_stats()

    def _on_tree_selected(self, _event=None):
        sel = self.tree.selection()
        self.admin_selection = int(sel[0]) if sel else None

    def _movie_dialog(self, heading, existing=None):
        dialog = tk.Toplevel(self.root)
        dialog.title(heading)
        dialog.configure(bg=BG_WINDOW)
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()

        valid_genres = [g for g in GENRES if g != "All"]
        inputs = {}
        rows = [
            ("Title", existing.title if existing else ""),
            ("Genre", existing.genre if (existing and existing.genre in valid_genres) else valid_genres[0]),
            ("Release Year", str(existing.release_year) if existing else ""),
            ("Rating (0-10)", str(existing.rating) if existing else ""),
            ("Synopsis", existing.synopsis if existing else ""),
        ]

        for idx, (label, val) in enumerate(rows):
            tk.Label(
                dialog, text=label, bg=BG_WINDOW, fg=TEXT_MAIN,
                font=("Segoe UI", 10, "bold")
            ).grid(row=idx, column=0, sticky="nw", padx=18, pady=9)

            if label == "Genre":
                ctrl = ttk.Combobox(dialog, values=valid_genres, state="readonly", width=36)
                ctrl.set(val)
            elif label == "Synopsis":
                ctrl = tk.Text(
                    dialog, width=38, height=5, bg=BG_INPUT, fg=TEXT_MAIN,
                    insertbackground=TEXT_MAIN, relief="flat", font=("Segoe UI", 10)
                )
                ctrl.insert("1.0", val)
            else:
                ctrl = tk.Entry(
                    dialog, width=40, bg=BG_INPUT, fg=TEXT_MAIN,
                    insertbackground=TEXT_MAIN, relief="flat", font=("Segoe UI", 10)
                )
                ctrl.insert(0, val)

            ctrl.grid(row=idx, column=1, padx=18, pady=9, ipady=5 if label != "Synopsis" else 0)
            inputs[label] = ctrl

        def save():
            title = inputs["Title"].get().strip()
            genre = inputs["Genre"].get().strip()
            synopsis = inputs["Synopsis"].get("1.0", tk.END).strip()
            try:
                year = int(inputs["Release Year"].get().strip())
                rating = float(inputs["Rating (0-10)"].get().strip())
                if not title or not synopsis:
                    raise ValueError("Title and synopsis are required.")
                if not (1888 <= year <= 2100):
                    raise ValueError("Year must be between 1888 and 2100.")
                if not (0.0 <= rating <= 10.0):
                    raise ValueError("Rating must be between 0 and 10.")
            except ValueError as err:
                messagebox.showerror("Invalid Input", str(err), parent=dialog)
                return

            try:
                if existing:
                    self.db.update_movie(existing.movie_id, title, genre, synopsis, year, rating)
                else:
                    self.db.add_movie(title, genre, synopsis, year, rating)
            except Exception as err:
                messagebox.showerror("Database Error", str(err), parent=dialog)
                return

            dialog.destroy()
            self.refresh_admin_table()
            self.select_genre(self.selected_genre)
            messagebox.showinfo("Saved", "Movie record saved.")

        bar = tk.Frame(dialog, bg=BG_WINDOW)
        bar.grid(row=len(rows), column=0, columnspan=2, pady=16)
        self._make_btn(bar, "Save", save, bg=ACCENT, fg="white").pack(side="left", padx=6)
        self._make_btn(bar, "Cancel", dialog.destroy).pack(side="left", padx=6)

    def open_add_form(self):
        self._movie_dialog("Add New Movie")

    def open_update_form(self):
        if not self.admin_selection:
            messagebox.showwarning("Select Movie", "Please select a row to update.")
            return
        movie = self.db.get_movie(self.admin_selection)
        if movie:
            self._movie_dialog("Update Movie", movie)

    def delete_movie(self):
        if not self.admin_selection:
            messagebox.showwarning("Select Movie", "Please select a row to delete.")
            return
        movie = self.db.get_movie(self.admin_selection)
        if movie and messagebox.askyesno("Confirm Delete", f"Delete '{movie.title}'?"):
            self.db.delete_movie(int(movie.movie_id))
            self.admin_selection = None
            self.refresh_admin_table()
            self.select_genre(self.selected_genre)
            messagebox.showinfo("Deleted", "Movie deleted.")


def run_app():
    root = tk.Tk()
    MovieApp(root)
    root.mainloop()
