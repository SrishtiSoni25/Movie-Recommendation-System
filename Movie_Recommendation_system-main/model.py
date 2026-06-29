import pandas as pd
import ast
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import zipfile

# LOAD DATASETS
with zipfile.ZipFile("dataset.zip") as z:
    movies = pd.read_csv(z.open("dataset/tmdb_5000_movies.csv"))
    credits = pd.read_csv(z.open("dataset/tmdb_5000_credits.csv"))

# MERGE
movies = movies.merge(credits, on='title')

# SELECT COLUMNS
movies = movies[['movie_id', 'title', 'overview', 'genres', 'keywords', 'cast', 'crew']]

# REMOVE NULLS
movies.dropna(inplace=True)

# CONVERT HELPERS
def convert(text):
    return [i['name'] for i in ast.literal_eval(text)]

def convert_cast(text):
    return [i['name'] for i in ast.literal_eval(text)][:3]

def fetch_director(text):
    return [i['name'] for i in ast.literal_eval(text) if i['job'] == 'Director'][:1]

movies['genres']   = movies['genres'].apply(convert)
movies['keywords'] = movies['keywords'].apply(convert)
movies['cast']     = movies['cast'].apply(convert_cast)
movies['crew']     = movies['crew'].apply(fetch_director)
movies['overview'] = movies['overview'].apply(lambda x: x.split())

# REMOVE SPACES FROM MULTI-WORD NAMES
for col in ['genres', 'keywords', 'cast', 'crew']:
    movies[col] = movies[col].apply(lambda x: [i.replace(" ", "") for i in x])

# BUILD TAGS
movies['tags'] = movies['overview'] + movies['genres'] + movies['keywords'] + movies['cast'] + movies['crew']

# ✅ FIX: .copy() prevents SettingWithCopyWarning and silent failures
new_df = movies[['movie_id', 'title', 'tags']].copy()
new_df['tags'] = new_df['tags'].apply(lambda x: " ".join(x).lower())

# VECTORIZE
cv = CountVectorizer(max_features=5000, stop_words='english')
vectors = cv.fit_transform(new_df['tags']).toarray()

# COSINE SIMILARITY
similarity = cosine_similarity(vectors)

# MOVIE LIST (exposed to app.py)
movie_list = new_df['title'].values

# RECOMMENDATION FUNCTION
def recommend_movies(movie_name):
    idx = new_df[new_df['title'] == movie_name].index[0]
    distances = similarity[idx]
    top5 = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]
    return [new_df.iloc[i[0]].title for i in top5]