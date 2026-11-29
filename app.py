from flask import Flask
from flask import send_file
from flask import jsonify
from flask import request
from flask import g
from datetime import datetime
import sqlite3

app = Flask("movies-api")
DB_PATH = "movies.db"

with sqlite3.connect(DB_PATH) as conn:
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            movies.id,
            movies.title,
            movies.year,
            movies.rating,
            directors.name AS director_name
        FROM movies
        JOIN directors ON movies.director_id = directors.id
        WHERE movies.year > 2022;
    """)

    for row in cursor:
        print(dict(row))

@app.teardown_appcontext
def close_db(exception):
    db = g.pop("db", None)
    if db is not None:
        db.close()

def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db


movies = [
    {
        "id": 1,
        "title": "The Matrix",
        "director": "The Wachowskis",
        "year": 1999,
        "watched": True,
    },
    {
        "id": 2,
        "title": "Inception",
        "director": "Christopher Nolan",
        "year": 2010,
        "watched": False,
    },
]

@app.get("/test")
def hello():
    db = get_db()
    return jsonify({"message": "test"})

@app.route("/movies", methods=["POST"])
def post_movie():
    data = request.get_json()
    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Title is required."        
        }), 400
    director = data.get("director")
    if not isinstance(director, str) or not director.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Director is required."
        }), 400
    year = data.get("year")
    current_year = datetime.now().year
    if not isinstance(year, int) or year < 1888 or year > current_year:
        return jsonify({
            "error": "validation_error",
            "message": f"Year must be between 1888 and {current_year}."
        }), 400
    watched = data.get("watched")
    if not isinstance(watched, bool):
        return jsonify({
            "error": "validation_error",
            "message": "Watched must be true or false."
        }), 400
    new_id = len(movies) + 1
    new_movie = {
        "id": new_id,
        "title": data["title"],
        "director": data["director"],
        "year": data["year"],
        "watched": data["watched"]
    }

    movies.append(new_movie)
    return jsonify(new_movie), 201
  
@app.route("/movies", methods=["GET"])
def get_movie():
    director = request.args.get("director")

    if director is None:
        result = movies
    else:
        result = [m for m in movies if m["director"] == director]

    return jsonify(result), 200

@app.route("/movies/<int:movie_id>", methods=["GET"])
def get_movie_by_id(movie_id):
    movie = next((m for m in movies if m["id"] == movie_id), None)

    if movie is None:
        return jsonify({
            "error": "not_found",
            "message": "Movie not found."
        }), 404

    return jsonify(movie)
@app.route("/movies/<int:movie_id>", methods=["PUT"])
def update_movie(movie_id):
    # find target
    movie = next((m for m in movies if m["id"] == movie_id), None)
    if movie is None:
        return jsonify({
            "error": "not_found",
            "message": "Movie not found."
        }), 404

    data = request.get_json()

    title = data.get("title")
    if not isinstance(title, str) or not title.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Title is required."
        }), 400

    director = data.get("director")
    if not isinstance(director, str) or not director.strip():
        return jsonify({
            "error": "validation_error",
            "message": "Director is required."
        }), 400

    year = data.get("year")
    current_year = datetime.now().year
    if not isinstance(year, int) or year < 1888 or year > current_year:
        return jsonify({
            "error": "validation_error",
            "message": f"Year must be between 1888 and {current_year}."
        }), 400

    watched = data.get("watched")
    if not isinstance(watched, bool):
        return jsonify({
            "error": "validation_error",
            "message": "Watched must be true or false."
        }), 400

    # replace fields (same id)
    movie["title"] = title
    movie["director"] = director
    movie["year"] = year
    movie["watched"] = watched

    return jsonify(movie), 200
@app.route("/movies/<int:movie_id>", methods=["DELETE"])
def delete_movie(movie_id):
    for movie in movies:
        if movie["id"] == movie_id:
            movies.remove(movie)
            return "", 204

    return jsonify({"error": "not_found", "message": "Movie not found."}), 404
@app.route("/")
# METHOD = GET by default
def home():
    print(movies)
    return send_file("index.html")

@app.route("/about")
def about():
    return "About this movies API"

if __name__ == "__main__":
    app.run(debug=True)