from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os

from pathlib import Path
from werkzeug.security import generate_password_hash, check_password_hash

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database.db"

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    conn = get_db()
    conn.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        department TEXT DEFAULT 'General',
        role TEXT DEFAULT 'Employee'
    );

    CREATE TABLE IF NOT EXISTS posts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        category TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS comments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        content TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY(post_id) REFERENCES posts(id) ON DELETE CASCADE,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS likes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        post_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        UNIQUE(post_id, user_id),
        FOREIGN KEY(post_id) REFERENCES posts(id) ON DELETE CASCADE,
        FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
    );
    """)
    conn.commit()

    # Demo account
    demo = conn.execute("SELECT id FROM users WHERE email = ?", ("demo@company.com",)).fetchone()
    if not demo:
        conn.execute(
            "INSERT INTO users(name,email,password,department,role) VALUES(?,?,?,?,?)",
            ("Demo Employee", "demo@company.com",
             generate_password_hash("demo123"), "Knowledge Management", "Employee")
        )
        conn.commit()
    conn.close()

def current_user():
    if "user_id" not in session:
        return None
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE id=?", (session["user_id"],)).fetchone()
    conn.close()
    return user

@app.context_processor
def inject_user():
    return {"current_user": current_user()}

@app.route("/")
def index():
    conn = get_db()
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()

    sql = """
        SELECT p.*, u.name, u.department,
        (SELECT COUNT(*) FROM likes l WHERE l.post_id=p.id) AS like_count,
        (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS comment_count
        FROM posts p JOIN users u ON p.user_id=u.id
        WHERE 1=1
    """
    params = []
    if q:
        sql += " AND (p.title LIKE ? OR p.content LIKE ?)"
        params += [f"%{q}%", f"%{q}%"]
    if category:
        sql += " AND p.category=?"
        params.append(category)
    sql += " ORDER BY p.created_at DESC"

    posts = conn.execute(sql, params).fetchall()
    categories = conn.execute("SELECT DISTINCT category FROM posts ORDER BY category").fetchall()
    conn.close()
    return render_template("index.html", posts=posts, categories=categories, q=q, category=category)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form["name"].strip()
        email = request.form["email"].strip().lower()
        password = request.form["password"]
        department = request.form["department"].strip() or "General"

        if not name or not email or not password:
            flash("Please fill all required fields.", "danger")
            return redirect(url_for("register"))

        conn = get_db()
        try:
            conn.execute(
                "INSERT INTO users(name,email,password,department) VALUES(?,?,?,?)",
                (name, email, generate_password_hash(password), department)
            )
            conn.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("login"))
        except sqlite3.IntegrityError:
            flash("Email already registered.", "danger")
        finally:
            conn.close()
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"].strip().lower()
        password = request.form["password"]

        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE email=?", (email,)).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            flash("Welcome back!", "success")
            return redirect(url_for("index"))

        flash("Invalid email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for("index"))

@app.route("/create", methods=["GET", "POST"])
def create_post():
    if not current_user():
        return redirect(url_for("login"))

    if request.method == "POST":
        title = request.form["title"].strip()
        content = request.form["content"].strip()
        category = request.form["category"].strip()

        if not title or not content or not category:
            flash("All fields are required.", "danger")
            return redirect(url_for("create_post"))

        conn = get_db()
        conn.execute(
            "INSERT INTO posts(user_id,title,content,category) VALUES(?,?,?,?)",
            (session["user_id"], title, content, category)
        )
        conn.commit()
        conn.close()
        flash("Knowledge post published.", "success")
        return redirect(url_for("index"))

    return render_template("create.html")

@app.route("/post/<int:post_id>")
def post_detail(post_id):
    conn = get_db()
    post = conn.execute("""
        SELECT p.*, u.name, u.department
        FROM posts p JOIN users u ON p.user_id=u.id
        WHERE p.id=?
    """, (post_id,)).fetchone()

    if not post:
        conn.close()
        return "Post not found", 404

    comments = conn.execute("""
        SELECT c.*, u.name
        FROM comments c JOIN users u ON c.user_id=u.id
        WHERE c.post_id=?
        ORDER BY c.created_at ASC
    """, (post_id,)).fetchall()

    likes = conn.execute("SELECT COUNT(*) AS n FROM likes WHERE post_id=?", (post_id,)).fetchone()["n"]
    liked = False
    if session.get("user_id"):
        liked = conn.execute(
            "SELECT 1 FROM likes WHERE post_id=? AND user_id=?",
            (post_id, session["user_id"])
        ).fetchone() is not None

    conn.close()
    return render_template("post.html", post=post, comments=comments, likes=likes, liked=liked)

@app.route("/post/<int:post_id>/like", methods=["POST"])
def like_post(post_id):
    if not current_user():
        return redirect(url_for("login"))

    conn = get_db()
    existing = conn.execute(
        "SELECT id FROM likes WHERE post_id=? AND user_id=?",
        (post_id, session["user_id"])
    ).fetchone()

    if existing:
        conn.execute("DELETE FROM likes WHERE id=?", (existing["id"],))
    else:
        conn.execute(
            "INSERT INTO likes(post_id,user_id) VALUES(?,?)",
            (post_id, session["user_id"])
        )
    conn.commit()
    conn.close()
    return redirect(url_for("post_detail", post_id=post_id))

@app.route("/post/<int:post_id>/comment", methods=["POST"])
def add_comment(post_id):
    if not current_user():
        return redirect(url_for("login"))

    content = request.form["content"].strip()
    if content:
        conn = get_db()
        conn.execute(
            "INSERT INTO comments(post_id,user_id,content) VALUES(?,?,?)",
            (post_id, session["user_id"], content)
        )
        conn.commit()
        conn.close()
    return redirect(url_for("post_detail", post_id=post_id))

@app.route("/dashboard")
def dashboard():
    if not current_user():
        return redirect(url_for("login"))

    conn = get_db()
    uid = session["user_id"]

    my_posts = conn.execute("""
        SELECT p.*,
        (SELECT COUNT(*) FROM likes l WHERE l.post_id=p.id) AS like_count,
        (SELECT COUNT(*) FROM comments c WHERE c.post_id=p.id) AS comment_count
        FROM posts p WHERE p.user_id=? ORDER BY p.created_at DESC
    """, (uid,)).fetchall()

    stats = {
        "posts": conn.execute("SELECT COUNT(*) n FROM posts WHERE user_id=?", (uid,)).fetchone()["n"],
        "likes": conn.execute("""
            SELECT COUNT(*) n FROM likes l JOIN posts p ON l.post_id=p.id WHERE p.user_id=?
        """, (uid,)).fetchone()["n"],
        "comments": conn.execute("""
            SELECT COUNT(*) n FROM comments c JOIN posts p ON c.post_id=p.id WHERE p.user_id=?
        """, (uid,)).fetchone()["n"],
        "contributors": conn.execute("SELECT COUNT(*) n FROM users").fetchone()["n"]
    }
    conn.close()
    return render_template("dashboard.html", my_posts=my_posts, stats=stats)

if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)