from flask import Flask, jsonify
from flask_cors import CORS
import pickle
import pandas as pd
import os

app = Flask(__name__)
CORS(app)

# Load model files from backend directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MOVIE_PATH = os.path.join(BASE_DIR, "movies.pkl")
SIM_PATH = os.path.join(BASE_DIR, "similarity.pkl")

try:
    movies_dict = pickle.load(open(MOVIE_PATH, 'rb'))
    movies_df = pd.DataFrame(movies_dict)
    similarity_matrix = pickle.load(open(SIM_PATH, 'rb'))
    print("Model files loaded successfully from backend folder.")
except FileNotFoundError:
    print("ERROR: movies.pkl or similarity.pkl not found in BACKEND folder.")
    exit()


@app.route('/')
def home():
    return "Movie Recommendation API is running!"


@app.route('/recommend/<movie_title>')
def get_recommendations(movie_title):
    try:
        # Find movie index
        movie_index = movies_df[movies_df['title'] == movie_title].index[0]

        # Similarity scores
        distances = similarity_matrix[movie_index]

        # Pick top 5 recommendations
        movie_list = sorted(
            list(enumerate(distances)),
            reverse=True,
            key=lambda x: x[1]
        )[1:6]

        recommendations = [movies_df.iloc[i[0]].title for i in movie_list]

        # Correct JSON format for frontend
        return jsonify({
            "query": movie_title,
            "recommendations": recommendations
        })

    except IndexError:
        return jsonify({"error": f"Movie '{movie_title}' not found in dataset."}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
