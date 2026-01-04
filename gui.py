import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import threading
import os
from pathlib import Path
from typing import List, Tuple, Optional
from PIL import Image, ImageTk
import database
import scanner
import api

class MovieScannerApp:
    # Constants
    WINDOW_TITLE = "Movie Scanner"
    WINDOW_SIZE = "1000x700"
    API_KEY_FILE = "api_key.txt"
    POSTERS_DIR = "posters"
    TREE_COLUMNS = ('Title', 'Genre', 'IMDB Score', 'Year', 'Director', 'Actors', 'Awards', 'Location', 'IMDB Link')
    COLUMN_WIDTHS = {
        'Title': 150,
        'Genre': 100,
        'IMDB Score': 80,
        'Year': 60,
        'Director': 120,
        'Actors': 200,
        'Awards': 150,
        'Location': 200,
        'IMDB Link': 150
    }
    LOCATION_COL_ID = '#8'
    IMDB_LINK_COL_ID = '#9'
    POSTER_COL_ID = '#1'
    TREE_HEIGHT = 15

    def __init__(self, root: tk.Tk) -> None:
        """Initialize the Movie Scanner application."""
        self.root = root
        self.root.title(self.WINDOW_TITLE)
        self.root.geometry(self.WINDOW_SIZE)
        self.sort_reverse = False

        # Create notebook
        self.notebook = ttk.Notebook(self.root)
        self.scan_tab = ttk.Frame(self.notebook)
        self.browse_tab = ttk.Frame(self.notebook)
        self.notebook.add(self.scan_tab, text="Scan")
        self.notebook.add(self.browse_tab, text="Browse Movies")
        self.notebook.pack(fill=tk.BOTH, expand=True)

        self.create_widgets()
        self.setup_bindings()
        self.load_initial_data()

    def create_widgets(self) -> None:
        """Create and layout all GUI widgets."""
        # Scan tab
        # Top: API Key
        tk.Label(self.scan_tab, text="OMDB API Key:").pack(pady=5)
        self.api_entry = tk.Entry(self.scan_tab, width=50)
        self.api_entry.pack(pady=5)

        # Middle section: Folders/Buttons on left, Poster on right
        middle_frame = tk.Frame(self.scan_tab)
        middle_frame.pack(fill=tk.X, padx=10, pady=5)

        left_frame = tk.Frame(middle_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        tk.Label(left_frame, text="Selected Folders:").pack(pady=5)
        self.folder_listbox = tk.Listbox(left_frame, height=5)
        self.folder_listbox.pack(fill=tk.X, pady=5)
        tk.Button(left_frame, text="Add Folder", command=self.add_folder).pack(pady=5)
        tk.Button(left_frame, text="Remove Folder", command=self.remove_folder).pack(pady=5)

        tk.Button(left_frame, text="Scan and Fetch Data", command=self.scan).pack(pady=10)

        # Poster on right
        self.scan_poster_label = tk.Label(middle_frame, text="Select a movie to view poster", bg='lightgray', relief='sunken', width=300)
        self.scan_poster_label.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

        # Progress bar
        self.progress = ttk.Progressbar(self.scan_tab, orient="horizontal", mode="determinate")
        self.progress.pack(fill=tk.X, padx=10, pady=5)

        # Browse tab
        tk.Button(self.browse_tab, text="Load Saved Movies", command=self.load_movies).pack(pady=5)

        # Bottom section: Filters on left, Poster on right
        browse_bottom = tk.Frame(self.browse_tab)
        browse_bottom.pack(fill=tk.X, padx=10, pady=5)

        # Filters
        filter_frame = ttk.LabelFrame(browse_bottom, text="Filters", padding="10")
        filter_frame.pack(side=tk.LEFT, fill=tk.Y)

        # Poster on right
        self.browse_poster_label = tk.Label(browse_bottom, text="Select a movie to view poster", bg='lightgray', relief='sunken', width=300)
        self.browse_poster_label.pack(side=tk.RIGHT, fill=tk.Y, padx=5, pady=5)

        # Row 0: Title and Year
        ttk.Label(filter_frame, text="Title:").grid(row=0, column=0, sticky='w', pady=2)
        self.title_filter = ttk.Entry(filter_frame)
        self.title_filter.grid(row=0, column=1, sticky='ew', pady=2, padx=(0,10))
        ttk.Label(filter_frame, text="Year:").grid(row=0, column=2, sticky='w', pady=2)
        self.year_filter = ttk.Entry(filter_frame)
        self.year_filter.grid(row=0, column=3, sticky='ew', pady=2)

        # Row 1: Min IMDB Score and Actor
        ttk.Label(filter_frame, text="Min IMDB Score:").grid(row=1, column=0, sticky='w', pady=2)
        self.imdb_filter = ttk.Entry(filter_frame)
        self.imdb_filter.grid(row=1, column=1, sticky='ew', pady=2, padx=(0,10))
        ttk.Label(filter_frame, text="Actor:").grid(row=1, column=2, sticky='w', pady=2)
        self.actor_filter = ttk.Entry(filter_frame)
        self.actor_filter.grid(row=1, column=3, sticky='ew', pady=2)

        # Row 2: Director and Genre
        ttk.Label(filter_frame, text="Director:").grid(row=2, column=0, sticky='w', pady=2)
        self.director_filter = ttk.Entry(filter_frame)
        self.director_filter.grid(row=2, column=1, sticky='ew', pady=2, padx=(0,10))
        ttk.Label(filter_frame, text="Genre:").grid(row=2, column=2, sticky='w', pady=2)
        self.genre_button = ttk.Button(filter_frame, text="Select Genres", command=self.open_genre_selector)
        self.genre_button.grid(row=2, column=3, sticky='ew', pady=2)
        self.selected_genres = []

        # Row 3: Show no data checkbox, Clear All, Apply Filters
        self.show_no_data = tk.BooleanVar(value=False)
        ttk.Checkbutton(filter_frame, text="Show movies with no data", variable=self.show_no_data, command=self.apply_filters).grid(row=3, column=0, columnspan=2, sticky='w', pady=5)
        ttk.Button(filter_frame, text="Clear All", command=self.clear_all_filters).grid(row=3, column=2, sticky='ew', pady=5, padx=(0,5))
        ttk.Button(filter_frame, text="Apply Filters", command=self.apply_filters).grid(row=3, column=3, sticky='ew', pady=5)

        # Configure grid weights
        filter_frame.grid_columnconfigure(0, weight=0)
        filter_frame.grid_columnconfigure(1, weight=1)
        filter_frame.grid_columnconfigure(2, weight=0)
        filter_frame.grid_columnconfigure(3, weight=1)

        # Results
        tk.Label(self.root, text="Movies:").pack(pady=5)
        tree_frame = tk.Frame(self.root)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        tree_container = tk.Frame(tree_frame)
        tree_container.pack(side=tk.TOP, fill=tk.BOTH, expand=True)
        self.tree = ttk.Treeview(tree_container, columns=self.TREE_COLUMNS, show='headings')
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        v_scrollbar = ttk.Scrollbar(tree_container, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(xscrollcommand=h_scrollbar.set, yscrollcommand=v_scrollbar.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        for col in self.TREE_COLUMNS:
            self.tree.heading(col, text=col, command=lambda c=col: self.sort_by(c))
            self.tree.column(col, width=self.COLUMN_WIDTHS.get(col, 100), stretch=False)

    def clear_all_filters(self) -> None:
        """Clear all filter inputs and selections."""
        self.title_filter.delete(0, tk.END)
        self.year_filter.delete(0, tk.END)
        self.imdb_filter.delete(0, tk.END)
        self.actor_filter.delete(0, tk.END)
        self.director_filter.delete(0, tk.END)
        self.selected_genres = []
        self.genre_button.config(text="Select Genres")
        self.show_no_data.set(False)
        # Reload all movies
        self.load_movies()

    def setup_bindings(self) -> None:
        """Set up event bindings for widgets."""
        self.tree.bind('<Double-1>', self.show_poster)
        self.tree.bind('<Button-1>', self.on_tree_click)
        self.tree.bind('<<TreeviewSelect>>', self.on_movie_select)

    def load_initial_data(self) -> None:
        """Load initial data like API key and movies."""
        # Load API key
        api_key_path = Path(self.API_KEY_FILE)
        try:
            with api_key_path.open('r') as f:
                self.api_entry.insert(0, f.read().strip())
        except FileNotFoundError:
            pass

        # Load existing movies
        database.create_table()
        self.load_movies()

    def add_folder(self) -> None:
        folder = filedialog.askdirectory()
        if folder and folder not in self.folder_listbox.get(0, tk.END):
            self.folder_listbox.insert(tk.END, folder)

    def remove_folder(self) -> None:
        selected = self.folder_listbox.curselection()
        if selected:
            self.folder_listbox.delete(selected[0])

    def scan(self) -> None:
        """Scan selected folders and fetch movie data."""
        api_key = self.api_entry.get()
        folders = list(self.folder_listbox.get(0, tk.END))
        if not folders or not api_key:
            messagebox.showerror("Error", "Enter API key and select at least one folder")
            return
        # Save API key
        api_key_path = Path(self.API_KEY_FILE)
        try:
            api_key_path.write_text(api_key)
        except IOError as e:
            messagebox.showerror("Error", f"Failed to save API key: {e}")
            return
        self.tree.delete(*self.tree.get_children())
        self.progress['value'] = 0
        thread = threading.Thread(target=self._scan_thread, args=(folders, api_key))
        thread.start()

    def _scan_thread(self, folders: List[str], api_key: str) -> None:
        """Thread function to scan folders and fetch movie data."""
        database.create_table()
        movies = scanner.find_movies(folders)
        total = len(movies)
        self.root.after(0, lambda: self.progress.config(maximum=total))
        for i, movie in enumerate(movies):
            title, year_hint = scanner.extract_title(movie)
            data = api.fetch_movie_data(title, year_hint, api_key)
            if data:
                imdb_id = data.get('imdbID')
                imdb_link = f"https://www.imdb.com/title/{imdb_id}/" if imdb_id and imdb_id != 'N/A' else None
                big = api.download_poster(data.get('Poster'), movie)
                database.insert_movie(movie, data, big)
                location = os.path.dirname(movie)
                values = (data.get('Title'), data.get('Genre'), data.get('imdbRating'), data.get('Year'), data.get('Director'), data.get('Actors'), data.get('Awards'), location, imdb_link)
                self.root.after(0, lambda v=values, m=movie: [self.tree.insert('', tk.END, values=v, tags=(m,)), self.progress.step(1)])
            else:
                database.insert_movie(movie, {'Title': 'No data'}, None)
                location = os.path.dirname(movie)
                values = ('No data', '', '', '', '', '', '', location, '')
                self.root.after(0, lambda v=values, m=movie: [self.tree.insert('', tk.END, values=v, tags=(m,)), self.progress.step(1)])

    def load_movies(self) -> None:
        """Load and display saved movies in the treeview."""
        self.tree.delete(*self.tree.get_children())
        movies = database.get_all_movies()
        if not self.show_no_data.get():
            movies = [m for m in movies if m[1] != 'No data']
        for movie in movies:
            paths = movie[10].split(',')
            locations = '\n'.join(os.path.dirname(p) for p in paths)
            values = (movie[1], movie[6], movie[4], movie[2], movie[5], movie[7], movie[8], locations, movie[12])
            self.tree.insert('', tk.END, values=values, tags=(paths[0],))  # Use first path for tag

    def get_unique_genres(self) -> List[str]:
        """Get all unique genres from the database."""
        movies = database.get_all_movies()
        genres = set()
        for movie in movies:
            if movie[6]:  # genre field
                for genre in movie[6].split(','):
                    genres.add(genre.strip())
        return sorted(list(genres))

    def open_genre_selector(self) -> None:
        """Open a popup window for selecting multiple genres."""
        top = tk.Toplevel(self.root)
        top.title("Select Genres")
        top.geometry("300x400")

        # Scrollable frame for checkboxes
        frame = tk.Frame(top)
        frame.pack(fill=tk.BOTH, expand=True)

        canvas = tk.Canvas(frame)
        scrollbar = tk.Scrollbar(frame, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Create checkboxes
        genres = self.get_unique_genres()
        self.genre_vars = {}
        for genre in genres:
            var = tk.BooleanVar(value=genre in self.selected_genres)
            chk = tk.Checkbutton(scrollable_frame, text=genre, variable=var, anchor='w')
            chk.pack(fill=tk.X, padx=5, pady=2)
            self.genre_vars[genre] = var

        # Buttons
        button_frame = tk.Frame(top)
        button_frame.pack(pady=10)
        tk.Button(button_frame, text="Select All", command=self.select_all_genres).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Deselect All", command=self.deselect_all_genres).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="OK", command=lambda: self.apply_genre_selection(top)).pack(side=tk.LEFT, padx=5)

    def select_all_genres(self) -> None:
        """Select all genres in the selector."""
        for var in self.genre_vars.values():
            var.set(True)

    def deselect_all_genres(self) -> None:
        """Deselect all genres in the selector."""
        for var in self.genre_vars.values():
            var.set(False)

    def apply_genre_selection(self, top: tk.Toplevel) -> None:
        """Apply the selected genres and close the popup."""
        self.selected_genres = [g for g, v in self.genre_vars.items() if v.get()]
        selected_text = ", ".join(self.selected_genres) if self.selected_genres else "Select Genres"
        self.genre_button.config(text=f"Genres: {selected_text}")
        top.destroy()

    def on_movie_select(self, event) -> None:
        """Handle movie selection to display poster."""
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            movie_path = item['tags'][0] if item['tags'] else None
            if movie_path:
                poster_path = database.get_poster_path(movie_path)
                if poster_path and Path(poster_path).exists():
                    try:
                        pil_img = Image.open(poster_path)
                        # Resize to fit the poster area (max 400x300)
                        pil_img.thumbnail((300, 444), Image.Resampling.LANCZOS)
                        img = ImageTk.PhotoImage(pil_img)
                        self.scan_poster_label.config(image=img, text="")
                        self.scan_poster_label.image = img  # Keep reference
                        self.browse_poster_label.config(image=img, text="")
                        self.browse_poster_label.image = img  # Keep reference
                    except Exception as e:
                        self.scan_poster_label.config(image="", text=f"Error loading poster: {e}")
                        self.browse_poster_label.config(image="", text=f"Error loading poster: {e}")
                else:
                    self.scan_poster_label.config(image="", text="No poster available")
                    self.browse_poster_label.config(image="", text="No poster available")
            else:
                self.scan_poster_label.config(image="", text="Select a movie to view poster")
                self.browse_poster_label.config(image="", text="Select a movie to view poster")
        else:
            self.scan_poster_label.config(image="", text="Select a movie to view poster")
            self.browse_poster_label.config(image="", text="Select a movie to view poster")

    def sort_by(self, col: str) -> None:
        """Sort the treeview by the specified column."""
        items = [(self.tree.set(k, col), k) for k in self.tree.get_children('')]
        items.sort(reverse=self.sort_reverse)
        self.sort_reverse = not self.sort_reverse
        for index, (val, k) in enumerate(items):
            self.tree.move(k, '', index)
        self.tree.heading(col, command=lambda: self.sort_by(col))

    def apply_filters(self) -> None:
        """Apply filters to display movies matching criteria."""
        title_f = self.title_filter.get().lower()
        year_f = self.year_filter.get().lower()
        min_imdb_f = self.imdb_filter.get().strip()
        actor_f = self.actor_filter.get().lower()
        director_f = self.director_filter.get().lower()

        # Get selected genres
        selected_genres = self.selected_genres

        self.tree.delete(*self.tree.get_children())
        movies = database.get_all_movies()
        if not self.show_no_data.get():
            movies = [m for m in movies if m[1] != 'No data']
        for movie in movies:
            # Title filter
            if title_f and title_f not in movie[1].lower():
                continue

            # Genre filter (multi-select)
            if selected_genres:
                movie_genres = [g.strip() for g in movie[6].split(',')] if movie[6] else []
                if not any(genre in movie_genres for genre in selected_genres):
                    continue

            # Year filter
            if year_f and year_f not in movie[2].lower():
                continue

            # Min IMDB filter
            if min_imdb_f:
                try:
                    min_score = float(min_imdb_f)
                    movie_score = float(movie[4]) if movie[4] and movie[4] != 'N/A' else 0
                    if movie_score < min_score:
                        continue
                except ValueError:
                    continue  # Skip if invalid number

            # Actor filter
            if actor_f and movie[6] and actor_f not in movie[6].lower():
                continue

            # Director filter
            if director_f and movie[5] and director_f not in movie[5].lower():
                continue

            # If all filters pass, add the movie
            paths = movie[10].split(',')
            locations = '\n'.join(os.path.dirname(p) for p in paths)
            values = (movie[1], movie[6], movie[4], movie[2], movie[5], movie[7], movie[8], locations, movie[12])
            self.tree.insert('', tk.END, values=values, tags=(paths[0],))

    def on_tree_click(self, event: tk.Event) -> None:
        """Handle single click on treeview."""
        col_id = self.tree.identify_column(event.x)
        if col_id == self.LOCATION_COL_ID:
            selected = self.tree.selection()
            if selected:
                item = self.tree.item(selected[0])
                locations_text = item['values'][7]
                locations = locations_text.split('\n')
                if len(locations) == 1:
                    folder_path = locations[0]
                    if folder_path and Path(folder_path).exists():
                        try:
                            os.startfile(folder_path)
                        except OSError as e:
                            messagebox.showerror("Error", f"Cannot open folder: {e}")
                else:
                    # Show popup with buttons for each location
                    self.show_location_popup(locations)
        elif col_id == self.IMDB_LINK_COL_ID:
            selected = self.tree.selection()
            if selected:
                item = self.tree.item(selected[0])
                imdb_link = item['values'][8]
                if imdb_link:
                    try:
                        os.startfile(imdb_link)
                    except OSError as e:
                        messagebox.showerror("Error", f"Cannot open link: {e}")

    def show_location_popup(self, locations: List[str]) -> None:
        """Show a popup with buttons for each location."""
        top = tk.Toplevel(self.root)
        top.title("Select Location")
        top.geometry("300x200")

        tk.Label(top, text="Choose a location to open:").pack(pady=10)

        for loc in locations:
            tk.Button(top, text=loc, command=lambda l=loc: self.open_location(l, top)).pack(pady=2)

    def open_location(self, location: str, top: tk.Toplevel) -> None:
        """Open the specified location and close the popup."""
        if location and Path(location).exists():
            try:
                os.startfile(location)
            except OSError as e:
                messagebox.showerror("Error", f"Cannot open folder: {e}")
        top.destroy()

    def show_poster(self, event: tk.Event) -> None:
        """Display poster for the selected movie."""
        col_id = self.tree.identify_column(event.x)
        if col_id == self.POSTER_COL_ID:
            selected = self.tree.selection()
            if selected:
                item = self.tree.item(selected[0])
                movie_path = item['tags'][0] if item['tags'] else None
                if movie_path:
                    poster_path = database.get_poster_path(movie_path)
                    if poster_path and Path(poster_path).exists():
                        try:
                            pil_img = Image.open(poster_path)
                            img = ImageTk.PhotoImage(pil_img)
                            top = tk.Toplevel(self.root)
                            top.title("Poster")
                            label = tk.Label(top, image=img)
                            label.image = img  # Keep reference
                            label.pack()
                        except Exception as e:
                            messagebox.showerror("Error", f"Cannot display poster: {e}")
                    else:
                        messagebox.showinfo("Info", "No poster available for this movie.")

if __name__ == "__main__":
    root = tk.Tk()
    app = MovieScannerApp(root)
    root.mainloop()
