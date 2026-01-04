# Movie Scanner

A desktop application for scanning movie folders, fetching movie metadata from the OMDB API, and managing your movie collection with a user-friendly GUI.

## Features

- **Folder Scanning**: Recursively scan selected folders for movie files (supports .mp4, .mkv, .avi, .mov, .wmv, .flv, .webm formats)
- **Smart Title Extraction**: Automatically extract movie titles from filenames or folder names when filenames are unclear
- **OMDB Integration**: Fetch comprehensive movie data including title, year, genre, rating, director, actors, awards, and poster images
- **Database Storage**: Store movie information in a local SQLite database
- **Tabbed Interface**:
  - **Scan Tab**: Configure API key, select folders, and initiate scanning
  - **Browse Movies Tab**: View stored movies with advanced filtering options
- **Advanced Filtering**: Filter movies by title, year, minimum IMDB score, actor, director, and genre (multi-select)
- **Poster Display**: View movie posters in dedicated areas within each tab
- **Clickable Links**: Direct links to IMDB pages for each movie
- **Folder Navigation**: Click on location columns to open movie folders
- **Data Management**: Option to hide movies with missing data

## Requirements

- Python 3.6+
- Required Python packages (install via `pip install -r requirements.txt`):
  - `requests`
  - `Pillow` (PIL)
  - `tkinter` (usually included with Python)

## Installation

1. Clone or download this repository
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Setup

### OMDB API Key

This application requires an API key from [OMDB API](http://www.omdbapi.com/apikey.aspx):

1. Visit the OMDB website and obtain a free API key
2. Launch the application
3. In the "Scan" tab, enter your API key in the text field
4. The key will be saved automatically for future use

## Usage

1. **Initial Setup**:
   - Enter your OMDB API key
   - Click "Add Folder" to select movie directories to scan

2. **Scanning Movies**:
   - Select folders containing movie files
   - Click "Scan and Fetch Data"
   - The application will scan for movie files and fetch metadata
   - Progress is shown in the progress bar

3. **Browsing Movies**:
   - Switch to the "Browse Movies" tab
   - Click "Load Saved Movies" to display all stored movies
   - Use filters to narrow down results:
     - Title, Year, Actor, Director: Text search
     - Min IMDB Score: Numeric minimum rating
     - Genre: Multi-select from popup
     - Show movies with no data: Checkbox to include failed API lookups

4. **Movie Information**:
   - Click on IMDB Link column to open the movie's IMDB page
   - Click on Location column to open the movie's folder
   - Select a movie to view its poster

## File Structure

- `main.py`: Application entry point
- `gui.py`: Main GUI implementation with tabbed interface
- `scanner.py`: Movie file discovery and title extraction logic
- `api.py`: OMDB API communication and poster downloading
- `database.py`: SQLite database operations
- `requirements.txt`: Python dependencies
- `movies.db`: SQLite database (created automatically)

## How Title Extraction Works

The application intelligently extracts movie titles:

1. First attempts to parse the filename for title and year
2. If no year is found in the filename, tries the parent folder name
3. Applies various cleaning rules to remove quality indicators, sources, etc.
4. Uses OMDB API to verify and get complete metadata

## Troubleshooting

- **No movies found**: Ensure selected folders contain supported video files
- **API errors**: Check your API key and internet connection
- **Poster not loading**: Verify write permissions in the application directory (posters are saved locally)

## License

This project is open source. Feel free to modify and distribute.
