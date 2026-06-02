from flask import Flask, jsonify, request
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity
)
import sqlite3

app = Flask(__name__)
app.config["JWT_SECRET_KEY"] = "super-secret-key"
jwt = JWTManager(app)


# ---------------------------------------
# DATABASE CONNECTION
# ---------------------------------------
def get_db_connection():
    conn = sqlite3.connect("notes.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------------------------------
# CREATE NOTES TABLE
# ---------------------------------------
def create_notes_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            content TEXT NOT NULL,
            user_id INTEGER NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# ---------------------------------------
# CREATE USERS TABLE
# ---------------------------------------
def create_users_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


# Call both table creators
create_notes_table()
create_users_table()


# ---------------------------------------
# HOME ROUTE
# ---------------------------------------
@app.route("/")
def home():
    return "Backend with Database + JWT is running 🚀"


# ---------------------------------------
# SIGNUP
# ---------------------------------------
@app.route("/api/signup", methods=["POST"])
def signup():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    hashed_password = generate_password_hash(password)

    try:
        conn = get_db_connection()
        conn.execute(
            "INSERT INTO users (email, password) VALUES (?, ?)",
            (email, hashed_password)
        )
        conn.commit()
        conn.close()

        return jsonify({"message": "User registered successfully ✅"})

    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists ❌"}), 400


# ---------------------------------------
# LOGIN
# ---------------------------------------
@app.route("/api/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    conn = get_db_connection()
    user = conn.execute(
        "SELECT * FROM users WHERE email = ?",
        (email,)
    ).fetchone()
    conn.close()

    if user and check_password_hash(user["password"], password):
        access_token = create_access_token(identity=str(user["id"]))
        return jsonify({
            "message": "Login successful ✅",
            "access_token": access_token
        })

    return jsonify({"error": "Invalid email or password ❌"}), 401


# ---------------------------------------
# ADD NOTE (JWT PROTECTED)
# ---------------------------------------
@app.route("/api/notes", methods=["POST"])
@jwt_required()
def add_note():
    data = request.get_json()
    content = data.get("content")
    user_id = int(get_jwt_identity())


    conn = get_db_connection()
    conn.execute(
        "INSERT INTO notes (content, user_id) VALUES (?, ?)",
        (content, user_id)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Note added successfully 📝"})


# ---------------------------------------
# GET NOTES (JWT PROTECTED)
# ---------------------------------------
@app.route("/api/notes", methods=["GET"])
@jwt_required()
def get_notes():
    user_id = get_jwt_identity()

    conn = get_db_connection()
    notes = conn.execute(
        "SELECT * FROM notes WHERE user_id = ?",
        (user_id,)
    ).fetchall()
    conn.close()

    notes_list = [
        {"id": note["id"], "content": note["content"]}
        for note in notes
    ]

    return jsonify(notes_list)


# ---------------------------------------
# UPDATE NOTE (JWT PROTECTED)
# ---------------------------------------
@app.route("/api/notes/<int:note_id>", methods=["PUT"])
@jwt_required()
def update_note(note_id):
    data = request.get_json()
    new_content = data.get("content")
    user_id = get_jwt_identity()

    conn = get_db_connection()
    note = conn.execute(
        "SELECT * FROM notes WHERE id = ? AND user_id = ?",
        (note_id, user_id)
    ).fetchone()

    if not note:
        return jsonify({"error": "Note not found ❌"}), 404

    conn.execute(
        "UPDATE notes SET content = ? WHERE id = ?",
        (new_content, note_id)
    )
    conn.commit()
    conn.close()

    return jsonify({"message": "Note updated successfully ✏️"})


# ---------------------------------------
# DELETE NOTE (JWT PROTECTED)
# ---------------------------------------
@app.route("/api/notes/<int:note_id>", methods=["DELETE"])
@jwt_required()
def delete_note(note_id):
    user_id = get_jwt_identity()

    conn = get_db_connection()
    note = conn.execute(
        "SELECT * FROM notes WHERE id = ? AND user_id = ?",
        (note_id, user_id)
    ).fetchone()

    if not note:
        return jsonify({"error": "Note not found ❌"}), 404

    conn.execute("DELETE FROM notes WHERE id = ?", (note_id,))
    conn.commit()
    conn.close()

    return jsonify({"message": "Note deleted successfully 🗑️"})


# ---------------------------------------
# RUN SERVER
# ---------------------------------------
if __name__ == "__main__":
    app.run(debug=True)
