import streamlit as st
from model import recommend_movies, movie_list

try:
    from posters import get_poster_url
    POSTERS_ENABLED = True
except Exception:
    POSTERS_ENABLED = False

# ---------------------------------------------------
# PAGE CONFIG
# ---------------------------------------------------
st.set_page_config(
    page_title=" Movie Recommendation",
    page_icon="🎬",
    layout="wide"
)

# Hero posters — using w342 for better quality, with TMDB proxy fallback
HERO_POSTERS = [
    ("https://image.tmdb.org/t/p/w342/9gk7adHYeDvHkCSEqAvQNLV5Uge.jpg", "The Dark Knight"),
    ("https://image.tmdb.org/t/p/w342/or06FN3Dka5tukK1e9sl16pB3iy.jpg", "Inception"),
    ("https://image.tmdb.org/t/p/w342/d5iIlFn5s0ImszYzBPb8JPIfbXD.jpg", "Interstellar"),
    ("https://image.tmdb.org/t/p/w342/f89U3ADr1oiB1s9GkdPOEpXUk5H.jpg", "Avatar"),
    ("https://image.tmdb.org/t/p/w342/arw2vcBveWOVZr6pxd9XTd1TdQa.jpg", "Gravity"),
]

page_style = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Bebas+Neue&display=swap');

*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
body, html { font-family: 'Inter', sans-serif; color: #e8e8f0; }

[data-testid="stHeader"],
[data-testid="stToolbar"],
[data-testid="stDecoration"],
footer, #MainMenu { display: none !important; }

[data-testid="stMainBlockContainer"],
[data-testid="stAppViewBlockContainer"] {
    padding: 0 !important;
    max-width: 100% !important;
}

/* ── Cinematic BG ── */
[data-testid="stAppViewContainer"] {
    background: #07070f;
    min-height: 100vh;
    position: relative;
}

[data-testid="stAppViewContainer"]::before {
    content: '';
    position: fixed;
    inset: 0;
    background:
        radial-gradient(ellipse 80% 50% at 50% -10%, rgba(229,9,20,0.12), transparent),
        radial-gradient(ellipse 60% 40% at 80% 60%, rgba(120,0,200,0.07), transparent),
        #07070f;
    z-index: 0;
    pointer-events: none;
}

[data-testid="stAppViewContainer"] > * {
    position: relative;
    z-index: 1;
}

/* ════════════════════════════════
   HOME PAGE
════════════════════════════════ */
.hero-section {
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    padding: 60px 24px 60px;
    animation: fadeUp 0.8s ease both;
}

@keyframes fadeUp {
    from { opacity: 0; transform: translateY(24px); }
    to   { opacity: 1; transform: translateY(0); }
}

.hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 7px;
    background: rgba(229,9,20,0.12);
    border: 1px solid rgba(229,9,20,0.3);
    border-radius: 50px;
    padding: 6px 16px;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: #ff6b6b;
    margin-bottom: 28px;
    animation: fadeUp 0.8s ease 0.05s both;
}

.hero-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(48px, 8vw, 96px);
    font-weight: 400;
    text-align: center;
    letter-spacing: 4px;
    color: #ffffff;
    line-height: 1;
    margin-bottom: 18px;
    animation: fadeUp 0.8s ease 0.1s both;
}

.hero-title span {
    background: linear-gradient(135deg, #e50914, #ff6b35);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}

.hero-subtitle {
    font-size: clamp(14px, 1.8vw, 17px);
    font-weight: 400;
    text-align: center;
    color: rgba(255,255,255,0.5);
    max-width: 480px;
    line-height: 1.8;
    margin-bottom: 52px;
    animation: fadeUp 0.8s ease 0.15s both;
}

/* ── Poster strip ── */
.poster-strip {
    display: flex;
    justify-content: center;
    align-items: flex-end;
    gap: 14px;
    margin-bottom: 52px;
    padding: 16px 0 20px;
    animation: fadeUp 0.8s ease 0.2s both;
}

.poster-strip-item {
    position: relative;
    border-radius: 14px;
    overflow: hidden;
    border: 1.5px solid rgba(255,255,255,0.08);
    background: #14142a;
    transition: transform 0.35s cubic-bezier(.22,.68,0,1.2), box-shadow 0.35s ease, border-color 0.3s;
    cursor: default;
    flex-shrink: 0;
}

.poster-strip-item:nth-child(1) { width: 90px;  height: 134px; }
.poster-strip-item:nth-child(2) { width: 100px; height: 150px; }
.poster-strip-item:nth-child(3) { width: 115px; height: 172px; }
.poster-strip-item:nth-child(4) { width: 115px; height: 172px; }
.poster-strip-item:nth-child(5) { width: 100px; height: 150px; }
.poster-strip-item:nth-child(6) { width: 90px;  height: 134px; }

.poster-strip-item img {
    width: 100%; height: 100%;
    object-fit: cover; display: block;
}

.poster-strip-item::after {
    content: '';
    position: absolute; inset: 0;
    background: linear-gradient(to top, rgba(0,0,0,0.5) 0%, transparent 50%);
    pointer-events: none;
}

.poster-strip-item:hover {
    transform: translateY(-10px) scale(1.04);
    box-shadow: 0 28px 56px rgba(0,0,0,0.8), 0 0 0 1.5px rgba(229,9,20,0.6);
    border-color: rgba(229,9,20,0.6);
    z-index: 2;
}

.poster-strip-item .p-fallback {
    display: none;
    position: absolute; inset: 0;
    align-items: center; justify-content: center;
    font-size: 28px;
    background: linear-gradient(160deg, #1e1e38, #0d0d1a);
}
.poster-strip-item.err img { opacity: 0; }
.poster-strip-item.err .p-fallback { display: flex; }

/* ── Search glass card ── */
.glass-card {
    background: rgba(255,255,255,0.04);
    backdrop-filter: blur(32px);
    -webkit-backdrop-filter: blur(32px);
    border: 1px solid rgba(255,255,255,0.10);
    border-radius: 24px;
    padding: 36px 40px 40px;
    width: 100%;
    max-width: 540px;
    margin: 0 auto;
    box-shadow:
        0 40px 80px rgba(0,0,0,0.5),
        inset 0 1px 0 rgba(255,255,255,0.08),
        0 0 0 1px rgba(255,255,255,0.03);
    animation: fadeUp 0.8s ease 0.25s both;
}

.glass-card-label {
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2.5px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.35);
    margin-bottom: 10px;
}

/* ── Selectbox overrides ── */
.stSelectbox label { display: none !important; }
.stSelectbox > div > div {
    background: rgba(255,255,255,0.06) !important;
    border: 1.5px solid rgba(255,255,255,0.12) !important;
    border-radius: 14px !important;
    color: #fff !important;
    font-size: 15px !important;
    font-weight: 500 !important;
    transition: border 0.2s, box-shadow 0.2s !important;
    min-height: 52px !important;
}

.stSelectbox > div > div:focus-within {
    border-color: rgba(74,144,217,0.6) !important;
    box-shadow: 0 0 0 3px rgba(74,144,217,0.15) !important;
}


.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #1a3a5c 0%, #0f2540 100%);
    color: #fff;
    font-size: 15px;
    font-weight: 800;
    letter-spacing: 1px;
    text-transform: uppercase;
    border: 1.5px solid rgba(74,144,217,0.30);
    border-radius: 14px;
    padding: 16px 32px;
    margin-top: 10px;
    cursor: pointer;
    transition: transform 0.2s ease, box-shadow 0.2s ease, background 0.2s ease, border-color 0.2s ease;
    box-shadow: 0 6px 28px rgba(20,70,130,0.40);
    position: relative;
    overflow: hidden;
}
.stButton > button::before {
    content: '';
    position: absolute;
    inset: 0;
    background: linear-gradient(135deg, rgba(255,255,255,0.07), transparent);
    border-radius: inherit;
}
.stButton > button:hover {
    transform: translateY(-2px);
    background: linear-gradient(135deg, #1f4878 0%, #132f52 100%);
    border-color: rgba(74,144,217,0.55);
    box-shadow: 0 12px 40px rgba(74,144,217,0.30);
}
.stButton > button:active { transform: translateY(0); }

/* ════════════════════════════════
   RESULTS PAGE
════════════════════════════════ */
.results-wrapper {
    max-width: 1240px;
    margin: 0 auto;
    padding: 64px 28px 80px;
    animation: fadeUp 0.6s ease both;
}

.results-header {
    text-align: center;
    margin-bottom: 56px;
}

.results-eyebrow {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 3px;
    text-transform: uppercase;
    color: #e50914;
    margin-bottom: 16px;
}

.results-eyebrow::before,
.results-eyebrow::after {
    content: '';
    display: inline-block;
    width: 28px;
    height: 1px;
    background: rgba(229,9,20,0.5);
}

.results-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: clamp(40px, 6vw, 70px);
    font-weight: 400;
    letter-spacing: 4px;
    color: #fff;
    margin-bottom: 14px;
    line-height: 1;
}

.results-because {
    font-size: 14px;
    color: rgba(255,255,255,0.38);
    letter-spacing: 0.3px;
}

.results-because strong {
    color: rgba(255,255,255,0.75);
    font-weight: 700;
}

/* ── Grid ── */
.movie-grid {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 20px;
    margin-bottom: 60px;
}
@media (max-width: 1100px) { .movie-grid { grid-template-columns: repeat(4, 1fr); } }
@media (max-width: 820px)  { .movie-grid { grid-template-columns: repeat(3, 1fr); } }
@media (max-width: 540px)  { .movie-grid { grid-template-columns: repeat(2, 1fr); } }

/* ── Card ── */
.movie-card {
    border-radius: 18px;
    overflow: hidden;
    border: 1.5px solid rgba(255,255,255,0.06);
    background: #0f0f1c;
    box-shadow: 0 4px 24px rgba(0,0,0,0.45);
    transition: transform 0.32s cubic-bezier(.22,.68,0,1.15),
                box-shadow 0.32s ease,
                border-color 0.3s;
    display: flex;
    flex-direction: column;
    animation: cardIn 0.5s ease both;
}

.movie-card:nth-child(1) { animation-delay: 0.04s; }
.movie-card:nth-child(2) { animation-delay: 0.10s; }
.movie-card:nth-child(3) { animation-delay: 0.16s; }
.movie-card:nth-child(4) { animation-delay: 0.22s; }
.movie-card:nth-child(5) { animation-delay: 0.28s; }

@keyframes cardIn {
    from { opacity: 0; transform: translateY(28px) scale(0.97); }
    to   { opacity: 1; transform: translateY(0) scale(1); }
}

.movie-card:hover {
    transform: translateY(-10px) scale(1.03);
    box-shadow:
        0 28px 60px rgba(0,0,0,0.75),
        0 0 0 1.5px rgba(229,9,20,0.5),
        0 0 40px rgba(229,9,20,0.12);
    border-color: rgba(229,9,20,0.5);
}

/* ── Poster ── */
.movie-card-poster {
    width: 100%;
    aspect-ratio: 2 / 3;
    position: relative;
    background: #13132a;
    overflow: hidden;
}

.movie-card-poster img {
    width: 100%; height: 100%;
    object-fit: cover; display: block;
    transition: transform 0.5s ease;
}
.movie-card:hover .movie-card-poster img { transform: scale(1.08); }

.movie-card-poster::after {
    content: '';
    position: absolute;
    bottom: 0; left: 0; right: 0;
    height: 80px;
    background: linear-gradient(to top, #0f0f1c 0%, transparent 100%);
    pointer-events: none;
    z-index: 1;
}

.card-rank {
    position: absolute;
    top: 12px; left: 12px;
    z-index: 3;
    width: 28px; height: 28px;
    border-radius: 50%;
    background: rgba(229,9,20,0.95);
    color: #fff;
    font-size: 11px;
    font-weight: 900;
    display: flex;
    align-items: center;
    justify-content: center;
    box-shadow: 0 2px 12px rgba(229,9,20,0.6);
    letter-spacing: 0;
}

.movie-card-poster .poster-fallback {
    display: none;
    position: absolute; inset: 0;
    align-items: center; justify-content: center;
    flex-direction: column; gap: 12px;
    background: linear-gradient(145deg, #1a1a30 0%, #0d0d1e 100%);
    font-size: 42px;
    z-index: 2;
}

.poster-fallback-label {
    font-size: 11px;
    font-weight: 600;
    letter-spacing: 1px;
    color: rgba(255,255,255,0.2);
    text-transform: uppercase;
    text-align: center;
    padding: 0 12px;
    max-width: 100%;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
}

.movie-card-poster.img-error img { opacity: 0; }
.movie-card-poster.img-error .poster-fallback { display: flex; }

/* ── Info ── */
.movie-card-info {
    padding: 14px 16px 18px;
    flex: 1;
    display: flex;
    flex-direction: column;
    gap: 8px;
    position: relative;
}

.movie-card-title {
    font-size: 13px;
    font-weight: 700;
    color: #f0f0ff;
    line-height: 1.4;
    display: -webkit-box;
    -webkit-line-clamp: 2;
    -webkit-box-orient: vertical;
    overflow: hidden;
}

.movie-card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-top: auto;
}

.match-badge {
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 0.5px;
    color: #4ade80;
    background: rgba(74,222,128,0.1);
    border: 1px solid rgba(74,222,128,0.25);
    padding: 3px 9px;
    border-radius: 50px;
}

.rec-badge {
    font-size: 9px;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: rgba(255,255,255,0.25);
}

/* ── Divider ── */
.divider {
    border: none; height: 1px;
    background: linear-gradient(90deg, transparent, rgba(255,255,255,0.07), transparent);
    margin: 0 0 40px;
}
</style>
"""

st.markdown(page_style, unsafe_allow_html=True)

# SESSION STATE
if "page" not in st.session_state:
    st.session_state.page = "home"

# ════════════════════════════════
# HOME PAGE
# ════════════════════════════════
if st.session_state.page == "home":

    strip_html = '<div class="poster-strip">'
    for url, title in HERO_POSTERS:
        strip_html += (
            f'<div class="poster-strip-item">'
            f'<img src="{url}" alt="{title}" loading="lazy"'
            f' onerror="this.closest(\'.poster-strip-item\').classList.add(\'err\')">'
            f'<div class="p-fallback">🎬</div>'
            f'</div>'
        )
    strip_html += '</div>'

    # 
    st.markdown(
        '<div class="hero-section">'
          '<div class="hero-badge"> Suggestion for you</div>'
          '<div class="hero-title"> Movie<span>Lens</span></div>'
          '<div class="hero-subtitle">Discover films you\'ll love — intelligent recommendations powered by content-based filtering.</div>'
          '<div class="glass-card">'
          '<div class="glass-card-label"> &nbsp; Search a movie you liked</div>',
        unsafe_allow_html=True
    )
    selected_movie = st.selectbox("movie", movie_list, label_visibility="collapsed")
    if st.button("  Show Recommendations"):
        st.session_state.selected_movie = selected_movie
        st.session_state.page = "results"
        st.rerun()
    st.markdown(
        '</div>'          # closes glass-card
          + strip_html +
        '</div>',         # closes hero-section
        unsafe_allow_html=True
    )
    # selected_movie = st.selectbox("movie", movie_list, label_visibility="collapsed")
    # if st.button("  Show Recommendations"):
    #     st.session_state.selected_movie = selected_movie
    #     st.session_state.page = "results"
    #     st.rerun()
    # st.markdown('</div>', unsafe_allow_html=True)

# ════════════════════════════════
# RESULTS PAGE
# ════════════════════════════════
elif st.session_state.page == "results":

    selected   = st.session_state.selected_movie
    recommendations = recommend_movies(selected)

    cards_html = '<div class="movie-grid">'
    match_pcts = [98, 95, 91, 88, 84]

    for idx, movie in enumerate(recommendations):
        rank = idx + 1
        pct  = match_pcts[idx] if idx < len(match_pcts) else 80

        if POSTERS_ENABLED:
            try:
                poster_url = get_poster_url(movie)
            except Exception:
                poster_url = ""
        else:
            poster_url = ""

        if not poster_url or "placeholder" in poster_url:
            poster_img   = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRZMTSf14g1VXfh0i35-LK4P4f2AAZC9hen_PX5OvM0D63cUh5cdRrlSjGh5RKp6jWejadZJA&s=10"
            poster_class = "img-error"
        else:
            poster_img   = poster_url
            poster_class = ""

        cards_html += f"""
        <div class="movie-card">
            <div class="movie-card-poster {poster_class}">
                <div class="card-rank">{rank}</div>
                <img src="{poster_img}" alt="{movie}" loading="lazy"
                     onerror="this.closest('.movie-card-poster').classList.add('img-error')">
                <div class="poster-fallback">
                    🎬
                    <span class="poster-fallback-label">{movie}</span>
                </div>
            </div>
            <div class="movie-card-info">
                <div class="movie-card-title">{movie}</div>
                <div class="movie-card-footer">
                    <span class="match-badge">✦ {pct}% match</span>
                    <span class="rec-badge">Suggestion for you</span>
                </div>
            </div>
        </div>
        """
    cards_html += '</div>'

    st.markdown(
        f'''
        <div class="results-wrapper">
            <div class="results-header">
                <div class="results-eyebrow">Suggestion for you</div>
                <div class="results-title"> Top Picks</div>
                <div class="results-because">Because you liked <strong>{selected}</strong></div>
            </div>
            <hr class="divider">
            {cards_html}
            <hr class="divider">
        </div>
        ''',
        unsafe_allow_html=True
    )

    col1, col2, col3 = st.columns([2, 1, 2])
    with col2:
        if st.button("⬅  Back"):
            st.session_state.page = "home"
            st.rerun()