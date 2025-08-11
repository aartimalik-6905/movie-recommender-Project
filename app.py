import streamlit as st
import pickle
import requests
import pandas as pd
import os

from streamlit_lottie import st_lottie

from io import BytesIO

def load_pickle_from_url(url):
    response = requests.get(url)
    response.raise_for_status()  # Make sure download was successful
    return pickle.load(BytesIO(response.content))


def load_data():
    movies_url = "https://github.com/aartimalik-6905/movie-recommender-Project/releases/download/v1.0/movies_dict.pkl"
    similarity_url = "https://github.com/aartimalik-6905/movie-recommender-Project/releases/download/v1.0/similarity.pkl"

    movies = load_pickle_from_url(movies_url)
    similarity = load_pickle_from_url(similarity_url)
    return movies, similarity

# --- CONFIGURATION & STYLING ---
st.set_page_config(
    page_title="Movie Recommender",
    page_icon="🎬",
    layout="wide"  # 👈 Use wide layout for a more modern look
)


# --- LOTTIE ANIMATION FUNCTION ---
# Function to load a Lottie animation from a URL
def load_lottieurl(url: str):
    r = requests.get(url)
    if r.status_code != 200:
        return None
    return r.json()


# --- DATA LOADING ---
# Caching the data loading functions for better performance
@st.cache_data
def load_data():
    movies_dict = pickle.load(open('movies_dict.pkl', 'rb'))
    movies = pd.DataFrame(movies_dict)
    similarity = pickle.load(open('similarity.pkl', 'rb'))
    return movies, similarity


movies, similarity = load_data()


# --- API & HELPER FUNCTIONS ---
def fetch_poster(movie_id):
    """Fetches the movie poster from TMDB API."""
    try:
        response = requests.get(
            f'https://api.themoviedb.org/3/movie/{movie_id}?api_key=451ae1cc1156985308ebe50c1d306714&language=en-US'
        )
        response.raise_for_status()  # Raises an HTTPError for bad responses
        data = response.json()
        poster_path = data.get('poster_path')
        if poster_path:
            return f"https://image.tmdb.org/t/p/w500/{poster_path}"
        else:
            return "https://via.placeholder.com/500x750?text=No+Poster+Available"
    except requests.exceptions.RequestException as e:
        st.error(f"API request failed: {e}")
        return "https://via.placeholder.com/500x750?text=API+Error"


def recommend(movie):
    """Finds the 5 most similar movies."""
    try:
        movie_index = movies[movies['title'] == movie].index[0]
        distances = similarity[movie_index]
        movies_list = sorted(list(enumerate(distances)), reverse=True, key=lambda x: x[1])[1:6]

        recommended_movies = []
        recommended_movies_posters = []

        for i in movies_list:
            movie_id = movies.iloc[i[0]].id
            recommended_movies.append(movies.iloc[i[0]].title)
            recommended_movies_posters.append(fetch_poster(movie_id))
        return recommended_movies, recommended_movies_posters
    except IndexError:
        st.error("Movie not found in the dataset. Please select another one.")
        return [], []


# --- UI & DISPLAY ---

# Display Lottie Animation and Header
lottie_animation_url = "https://lottie.host/e2c65a07-1698-4d68-80e9-12f831498144/j4r23a48eP.json"
lottie_anim = load_lottieurl(lottie_animation_url)

with st.container():
    st.title("🎬 Movie Recommender System")
    st.write("---")
    left_col, right_col = st.columns([3, 1])
    with left_col:
        st.subheader("Find Your Next Favorite Movie!")
        st.write(
            "Select a movie you love, and we'll suggest 5 similar movies for you to watch."
        )
    with right_col:
        if lottie_anim:
            st_lottie(lottie_anim, height=200, key="movie_animation")

# Main recommender interface
st.write("##")  # Adds a little vertical space
selected_movie = st.selectbox(
    "Type or select a movie from the dropdown",
    movies['title'].values
)

if st.button('**Get Recommendations**', use_container_width=True):
    with st.spinner('Finding recommendations...'):
        names, posters = recommend(selected_movie)

    if names:
        st.write("---")
        st.subheader("Here are your recommended movies:")

        # Display recommendations in styled columns
        # Display recommendations in styled columns
        cols = st.columns(5)
        for i, col in enumerate(cols):
            with col:
                st.image(posters[i], caption=names[i], use_container_width=True)