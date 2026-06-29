"""
posters.py
----------
Handles all poster fetching logic for the movie recommendation app.
Completely separate from recommendation logic in model.py.

Usage:
    from posters import get_poster_url, build_poster_mapping

Strategy:
    1. Use TMDB movie ID (available in the dataset) to fetch poster_path
       via the TMDB API — no title search needed, more reliable.
    2. Cache results in a local CSV (poster_cache.csv) so API is only
       called once per movie, not on every app reload.
    3. If no API key is set, or the API call fails, return a placeholder.
"""

import os
import requests
import pandas as pd
import zipfile

# ---------------------------------------------------
# CONFIG
# ---------------------------------------------------

TMDB_API_KEY = os.getenv("TMDB_API_KEY", "")          # Set in .env or environment
TMDB_IMAGE_BASE = "https://image.tmdb.org/t/p/w500"
TMDB_API_BASE   = "https://api.themoviedb.org/3/movie"
CACHE_FILE      = "poster_cache.csv"

# Placeholder shown when no poster is available
PLACEHOLDER_URL = "https://via.placeholder.com/500x750/12121e/555577?text=No+Poster"

# ---------------------------------------------------
# CACHE HELPERS
# ---------------------------------------------------

def _load_cache() -> dict:
    """Load poster cache from CSV into a {movie_id: poster_url} dict."""
    if os.path.exists(CACHE_FILE):
        df = pd.read_csv(CACHE_FILE, dtype={"movie_id": int, "poster_url": str})
        return dict(zip(df["movie_id"].tolist(), df["poster_url"].tolist()))
    return {}


def _save_cache(cache: dict) -> None:
    """Persist the cache dict back to CSV."""
    df = pd.DataFrame(
        list(cache.items()),
        columns=["movie_id", "poster_url"]
    )
    df.to_csv(CACHE_FILE, index=False)


# ---------------------------------------------------
# SINGLE POSTER FETCH
# ---------------------------------------------------

def fetch_poster_from_tmdb(movie_id: int) -> str:
    """
    Call the TMDB API for a single movie_id.
    Returns the full image URL or PLACEHOLDER_URL on failure.
    Requires TMDB_API_KEY to be set.
    """
    if not TMDB_API_KEY:
        return PLACEHOLDER_URL

    try:
        url = f"{TMDB_API_BASE}/{movie_id}"
        params = {"api_key": TMDB_API_KEY, "language": "en-US"}
        response = requests.get(url, params=params, timeout=5)

        if response.status_code == 200:
            data = response.json()
            poster_path = data.get("poster_path", "")
            if poster_path:
                return f"{TMDB_IMAGE_BASE}{poster_path}"

    except requests.RequestException:
        pass

    return PLACEHOLDER_URL


# ---------------------------------------------------
# POSTER MAPPING BUILDER
# ---------------------------------------------------

def build_poster_mapping() -> dict:
    """
    Build a {title: poster_url} mapping for all movies in the dataset.

    - Loads movie_id → title from the dataset zip.
    - Checks the local cache first.
    - Fetches missing posters from TMDB API.
    - Saves updated cache to disk.

    Returns:
        dict: { "Inception": "https://image.tmdb.org/...", ... }
    """
    # Load movie_id ↔ title from dataset
    with zipfile.ZipFile("dataset.zip") as z:
        movies_df = pd.read_csv(
            z.open("dataset/tmdb_5000_movies.csv"),
            usecols=["id", "title"]
        )

    # The TMDB dataset uses column "id" as the movie ID
    movies_df = movies_df.rename(columns={"id": "movie_id"})
    movies_df["movie_id"] = movies_df["movie_id"].astype(int)

    cache = _load_cache()
    updated = False

    for _, row in movies_df.iterrows():
        mid = int(row["movie_id"])
        if mid not in cache:
            cache[mid] = fetch_poster_from_tmdb(mid)
            updated = True

    if updated:
        _save_cache(cache)

    # Build title → url mapping
    poster_mapping = {}
    for _, row in movies_df.iterrows():
        mid = int(row["movie_id"])
        poster_mapping[row["title"]] = cache.get(mid, PLACEHOLDER_URL)

    return poster_mapping


# ---------------------------------------------------
# TITLE → MOVIE_ID LOOKUP (built once from dataset)
# ---------------------------------------------------

_title_to_id: dict = {}

def _get_title_to_id() -> dict:
    """Load title → movie_id mapping from dataset zip (once)."""
    global _title_to_id
    if not _title_to_id:
        with zipfile.ZipFile("dataset.zip") as z:
            movies_df = pd.read_csv(
                z.open("dataset/tmdb_5000_movies.csv"),
                usecols=["id", "title"]
            )
        movies_df = movies_df.rename(columns={"id": "movie_id"})
        movies_df["movie_id"] = movies_df["movie_id"].astype(int)
        _title_to_id = dict(zip(movies_df["title"], movies_df["movie_id"]))
    return _title_to_id


# ---------------------------------------------------
# SIMPLE LOOKUP (used in app.py)
# ---------------------------------------------------

# In-memory poster cache for this session
_poster_cache: dict = {}

def get_poster_url(title: str) -> str:
    """
    Return the poster URL for a given movie title.
    - Checks in-memory cache first (instant).
    - Then checks CSV cache on disk.
    - Only calls TMDB API if not cached anywhere.
    - Falls back to PLACEHOLDER_URL if not found.

    Args:
        title: Exact movie title string.

    Returns:
        Full TMDB image URL or placeholder URL.
    """
    global _poster_cache

    # Return from in-memory cache if available
    if title in _poster_cache:
        return _poster_cache[title]

    # Load disk cache and check there
    disk_cache = _load_cache()
    title_to_id = _get_title_to_id()
    movie_id = title_to_id.get(title)

    if movie_id is not None and movie_id in disk_cache:
        url = disk_cache[movie_id]
        _poster_cache[title] = url
        return url

    # Not cached — fetch from TMDB for just this one movie
    if movie_id is not None:
        url = fetch_poster_from_tmdb(movie_id)
        disk_cache[movie_id] = url
        _save_cache(disk_cache)
        _poster_cache[title] = url
        return url

    _poster_cache[title] = PLACEHOLDER_URL
    return PLACEHOLDER_URL
