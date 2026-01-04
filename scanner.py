import os

def find_movies(directories):
    movie_extensions = ['.mp4', '.mkv', '.avi', '.mov', '.wmv', '.flv', '.webm']
    movies = []
    for directory in directories:
        for root, dirs, files in os.walk(directory):
            for file in files:
                if any(file.lower().endswith(ext) for ext in movie_extensions):
                    movies.append(os.path.join(root, file))
    return movies

def extract_title(filepath):
    import re
    import datetime
    filename = os.path.basename(filepath)
    name = os.path.splitext(filename)[0]
    print(f"Extracting title from filename: {name}")
    current_year = datetime.datetime.now().year
    year = None
    title_end = len(name)
    # First, try bracketed year [year] or (year)
    match = re.search(r'\[(\d{4})\]|\((\d{4})\)', name)
    if match:
        y = int(match.group(1) or match.group(2))
        if 1900 <= y <= current_year:
            year = str(y)
            title_end = match.start()
    # If no bracketed year, try standalone year
    if not year:
        year_match = re.search(r'\b(19|20)(\d{2})\b', name)
        if year_match:
            y = int(year_match.group())
            if 1900 <= y <= current_year:
                year = str(y)
                title_end = year_match.start()
    
    # If still no year from filename, try folder name
    if not year:
        folder_name = os.path.basename(os.path.dirname(filepath))
        name = folder_name
        print(f"Trying folder name: {name}")
        # Reset title_end
        title_end = len(name)
        # Try bracketed year
        match = re.search(r'\[(\d{4})\]|\((\d{4})\)', name)
        if match:
            y = int(match.group(1) or match.group(2))
            if 1900 <= y <= current_year:
                year = str(y)
                title_end = match.start()
        # Try standalone year
        if not year:
            year_match = re.search(r'\b(19|20)(\d{2})\b', name)
            if year_match:
                y = int(year_match.group())
                if 1900 <= y <= current_year:
                    year = str(y)
                    title_end = year_match.start()
    
    # Remove common suffixes
    raw_title = re.sub(r'-[^-]+$', '', name)  # Remove group like -GalaxyRG
    raw_title = raw_title[:title_end].strip()
    raw_title = re.sub(r'\b(1080p|720p|480p|2160p|4K)\b.*$', '', raw_title, flags=re.IGNORECASE)
    raw_title = re.sub(r'\b(WEBRip|BluRay|DVDRip|HDRip|WEB-DL|BDRip|CD1|CD2|CD3)\b.*$', '', raw_title, flags=re.IGNORECASE)
    raw_title = re.sub(r'\b(\d{3,4}MB|\d+\.\d+GB)\b.*$', '', raw_title)
    raw_title = re.sub(r'\b(DD\d+\.\d+|AAC|DTS|AC3)\b.*$', '', raw_title)
    raw_title = re.sub(r'\bx264|x265|h264|h265\b.*$', '', raw_title, flags=re.IGNORECASE)
    raw_title = re.sub(r'-\w+$', '', raw_title)
    title = raw_title.replace('_', ' ').replace('.', ' ')
    title = re.sub(r'\s+', ' ', title)  # Multiple spaces to single
    title = title.strip()
    print(f"Extracted title: {title}, year: {year}")
    return title, year
