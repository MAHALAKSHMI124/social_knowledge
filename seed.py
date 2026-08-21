from app import get_db, init_db
from werkzeug.security import generate_password_hash

init_db()
conn = get_db()
uid = conn.execute("SELECT id FROM users WHERE email=?", ("demo@company.com",)).fetchone()["id"]

posts = [
    ("How we reduced report preparation time", "A reusable checklist and template reduced monthly reporting effort. The key lesson was to standardise repetitive work.", "Best Practice"),
    ("New employee onboarding lesson", "Pairing new employees with experienced colleagues for the first week improved practical knowledge transfer.", "Lessons Learned"),
    ("Using collaboration tools for project learning", "Short project retrospectives after milestones help teams capture what worked and what should change.", "Technology")
]
for title, content, category in posts:
    exists = conn.execute("SELECT id FROM posts WHERE title=?", (title,)).fetchone()
    if not exists:
        conn.execute("INSERT INTO posts(user_id,title,content,category) VALUES(?,?,?,?)",
                     (uid,title,content,category))
conn.commit()
conn.close()
print("Sample data inserted.")
