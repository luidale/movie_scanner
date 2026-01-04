import sqlite3

def get_connection():
    return sqlite3.connect('movies.db')

def create_table():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS movies (
        id INTEGER PRIMARY KEY,
        title TEXT,
        year TEXT,
        plot TEXT,
        rating TEXT,
        director TEXT,
        genre TEXT,
        actors TEXT,
        awards TEXT,
        local_poster TEXT,
        paths TEXT,
        imdb_id TEXT,
        imdb_link TEXT
    )''')
    conn.commit()
    conn.close()

def insert_movie(path, data, local_poster=None):
    conn = get_connection()
    cursor = conn.cursor()
    title = data.get('Title')
    year = data.get('Year')
    imdb_id = data.get('imdbID')
    imdb_link = f"https://www.imdb.com/title/{imdb_id}/" if imdb_id and imdb_id != 'N/A' else None
    # Check if movie already exists by title and year
    cursor.execute('SELECT id, paths FROM movies WHERE title = ? AND year = ?', (title, year))
    row = cursor.fetchone()
    if row:
        print(f"Updating existing movie: {title} ({year})")
        # Update paths if not already in
        existing_paths = row[1] or ''
        if path not in existing_paths.split(','):
            print(f"Adding new path for movie: {path}")
            new_paths = existing_paths + (',' if existing_paths else '') + path
            print(f"Adding new path for movie: {new_paths}")
            cursor.execute('UPDATE movies SET paths = ? WHERE id = ?', (new_paths, row[0]))
        # Update IMDB data if available
        if imdb_id:
            cursor.execute('UPDATE movies SET imdb_id = ?, imdb_link = ? WHERE id = ?', (imdb_id, imdb_link, row[0]))
        # Update other fields if needed, but for now assume same
    else:
        # Insert new
        print(f"Inserting movie: {title} ({year})")
        cursor.execute('''INSERT INTO movies (title, year, plot, rating, director, genre, actors, awards, local_poster, paths, imdb_id, imdb_link)
                          VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                       (title, year, data.get('Plot'), data.get('imdbRating'), data.get('Director'), data.get('Genre'), data.get('Actors'), data.get('Awards'), local_poster, path, imdb_id, imdb_link))
    conn.commit()
    conn.close()

def get_all_movies():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT * FROM movies')
    rows = cursor.fetchall()
    print(f"Fetched {len(rows)} movies from database.")
    conn.close()
    return rows

def get_poster_path(movie_path):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute('SELECT local_poster FROM movies WHERE instr(paths, ?) > 0', (movie_path,))
    row = cursor.fetchone()
    conn.close()
    return row[0] if row else None
