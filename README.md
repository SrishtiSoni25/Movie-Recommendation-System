# Movie-Recommendation-System
# 🎬 Movie Recommendation System

An intelligent **Movie Recommendation System** built using **Machine Learning** that recommends movies based on user preferences. The system analyzes similarities between movies and suggests the most relevant titles using content-based filtering techniques.

---

## 📖 Overview

Finding the right movie to watch can be overwhelming due to the vast number of available options. This project simplifies the process by providing personalized movie recommendations based on the movie selected by the user.

The recommendation engine uses movie metadata such as genres, keywords, cast, crew, and overview to calculate similarity between movies and generate accurate recommendations.

---

## ✨ Features

* 🎥 Search movies by title
* 🤖 AI-powered movie recommendations
* 📊 Content-Based Recommendation System
* ⚡ Fast similarity search
* 🎯 Top N recommended movies
* 🖥️ Simple and user-friendly interface

---

## 🛠️ Tech Stack

### Programming Language

* Python

### Libraries

* Pandas
* NumPy
* Scikit-learn
* NLTK

### Machine Learning

* CountVectorizer
* Cosine Similarity

### Frontend

* Streamlit 

### Dataset

* TMDB 5000 Movie Dataset

---

## 📂 Project Structure

```text
Movie-Recommendation-System/
│
├── app.py
├── movie_recommender.ipynb
├── requirements.txt
├── README.md
│
├── data/
│   ├── movies.csv
│   └── credits.csv
│
├── models/
│   ├── movie_list.pkl
│   └── similarity.pkl
│
└── assets/
    └── screenshots/
```

---

## ⚙️ How It Works

1. Load the movie dataset.
2. Clean and preprocess the data.
3. Combine important movie features such as:

   * Genres
   * Keywords
   * Cast
   * Crew
   * Overview
4. Convert textual data into numerical vectors using **CountVectorizer**.
5. Calculate movie similarity using **Cosine Similarity**.
6. When a user selects a movie, retrieve the most similar movies and display them as recommendations.

---

## 🚀 Installation

### Clone the repository

```bash
git clone https://github.com/SrishtiSoni25/Movie-Recommendation-System.git
```

### Navigate to the project folder

```bash
cd Movie-Recommendation-System
```

### Install dependencies

```bash
pip install -r requirements.txt
```

### Run the application

```bash
streamlit run app.py
```

or, if using Flask:

```bash
python app.py
```

---

## 📊 Machine Learning Pipeline

* Data Collection
* Data Cleaning
* Feature Engineering
* Text Vectorization
* Similarity Matrix Generation
* Recommendation Engine
* User Interface

---

## 📸 Screenshots

Add screenshots of your application here.

* Home Page
* Recommendation Results
* Movie Details

---

## 🔮 Future Enhancements

* User Login & Authentication
* Collaborative Filtering
* Hybrid Recommendation System
* Movie Posters using TMDB API
* User Ratings & Reviews
* Watchlist Feature
* Trending Movies Section
* Genre-Based Recommendations
* Deep Learning Recommendation Models

---

## 📈 Learning Outcomes

Through this project, I gained practical experience in:

* Machine Learning
* Recommendation Systems
* Natural Language Processing (NLP)
* Data Preprocessing
* Feature Engineering
* Cosine Similarity
* Model Serialization
* Python Development
* Building Interactive Applications

---

## 🤝 Contributing

Contributions, suggestions, and improvements are welcome. Feel free to fork this repository and submit a pull request.

---

## 📄 License

This project is intended for educational and learning purposes.

---

## 👩‍💻 Author

**Srishti Kumari**

* GitHub: https://github.com/SrishtiSoni25
* LinkedIn: *(https://www.linkedin.com/in/srishti-kumari-6135a8224/)*

If you found this project useful, consider giving it a ⭐ on GitHub.
