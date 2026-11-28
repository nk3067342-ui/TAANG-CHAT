import os
import sqlite3
import uuid
from datetime import datetime
from functools import wraps
from pathlib import Path

from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = Path(os.environ.get("DATA_DIR", BASE_DIR / "data"))
UPLOAD_DIR = Path(os.environ.get("UPLOAD_DIR", DATA_DIR / "uploads"))
DATA_DIR.mkdir(parents=True, exist_ok=True)
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)
DB_PATH = Path(os.environ.get("DATABASE_PATH", DATA_DIR / "taang_chat.db"))

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "CHANGE-THIS-TO-A-LONG-RANDOM-SECRET")
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024 * 1024
app.config["UPLOAD_FOLDER"] = str(UPLOAD_DIR)
ALLOWED_EXTENSIONS = {
    "png", "jpg", "jpeg", "gif", "webp", "mp4", "mov", "webm",
    "pdf", "doc", "docx", "xls", "xlsx", "ppt", "pptx",
    "txt", "zip", "rar", "csv"
}

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            sender_id INTEGER NOT NULL,
            receiver_id INTEGER NOT NULL,
            body TEXT NOT NULL DEFAULT '',
            file_name TEXT,
            stored_name TEXT,
            sent_at TEXT NOT NULL,
            FOREIGN KEY(sender_id) REFERENCES users(id),
            FOREIGN KEY(receiver_id) REFERENCES users(id)
        )""")
        conn.commit()

init_db()

def login_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            return redirect(url_for("index"))
        return fn(*args, **kwargs)
    return wrapped

def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route("/", methods=["GET", "POST"])
def index():
    if "user_id" in session:
        return redirect(url_for("chat"))
    mode = request.args.get("mode", "login")
    if request.method == "POST":
        action = request.form.get("action", "login")
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(username) > 30:
            flash("Username ကို အနည်းဆုံး ၃ လုံး၊ အများဆုံး ၃၀ လုံး ထည့်ပါ။", "error")
            return render_template("index.html", mode=action)
        if len(password) < 8:
            flash("Password ကို အနည်းဆုံး ၈ လုံး ထည့်ပါ။", "error")
            return render_template("index.html", mode=action)
        with db() as conn:
            if action == "register":
                try:
                    cur = conn.execute(
                        "INSERT INTO users(username,password_hash,created_at) VALUES(?,?,?)",
                        (username, generate_password_hash(password), datetime.utcnow().isoformat())
                    )
                    conn.commit()
                    session["user_id"] = cur.lastrowid
                    session["username"] = username
                    return redirect(url_for("chat"))
                except sqlite3.IntegrityError:
                    flash("ဒီ Username ကို အသုံးပြုပြီးသားပါ။ တခြားနာမည်ရွေးပါ။", "error")
                    return render_template("index.html", mode="register")
            user = conn.execute("SELECT * FROM users WHERE username=?", (username,)).fetchone()
            if user and check_password_hash(user["password_hash"], password):
                session["user_id"] = user["id"]
                session["username"] = user["username"]
                return redirect(url_for("chat"))
        flash("Username သို့မဟုတ် Password မှားနေပါတယ်။ အကောင့်မရှိသေးရင် Register လုပ်ပါ။", "error")
        return render_template("index.html", mode="login")
    return render_template("index.html", mode=mode)

@app.route("/chat")
@login_required
def chat():
    with db() as conn:
        users = conn.execute("SELECT id, username FROM users WHERE id != ? ORDER BY username",
                             (session["user_id"],)).fetchall()
    selected = request.args.get("with", type=int)
    if selected:
        with db() as conn:
            valid = conn.execute("SELECT id FROM users WHERE id=?", (selected,)).fetchone()
        if not valid or selected == session["user_id"]:
            selected = None
    return render_template("chat.html", users=users, selected=selected,
                           username=session.get("username"))

@app.get("/api/messages/<int:other_id>")
@login_required
def get_messages(other_id):
    with db() as conn:
        valid = conn.execute("SELECT id FROM users WHERE id=?", (other_id,)).fetchone()
        if not valid or other_id == session["user_id"]:
            return jsonify({"error": "Invalid user"}), 404
        rows = conn.execute("""
            SELECT m.id,m.sender_id,m.receiver_id,m.body,m.file_name,m.stored_name,m.sent_at,
                   u.username AS sender_name
            FROM messages m JOIN users u ON u.id=m.sender_id
            WHERE (m.sender_id=? AND m.receiver_id=?) OR (m.sender_id=? AND m.receiver_id=?)
            ORDER BY m.id ASC LIMIT 300
        """, (session["user_id"], other_id, other_id, session["user_id"])).fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/send/<int:other_id>")
@login_required
def send_message(other_id):
    body = request.form.get("body", "").strip()
    upload = request.files.get("file")
    file_name = stored_name = None
    if upload and upload.filename:
        original = secure_filename(upload.filename)
        if not original or not allowed_file(original):
            return jsonify({"error": "ဒီဖိုင်အမျိုးအစားကို ခွင့်မပြုပါ။"}), 400
        stored_name = uuid.uuid4().hex + "_" + original
        upload.save(UPLOAD_DIR / stored_name)
        file_name = original
    if not body and not stored_name:
        return jsonify({"error": "စာ သို့မဟုတ် ဖိုင်တစ်ခု ထည့်ပါ။"}), 400
    with db() as conn:
        valid = conn.execute("SELECT id FROM users WHERE id=?", (other_id,)).fetchone()
        if not valid or other_id == session["user_id"]:
            return jsonify({"error": "အသုံးပြုသူ မမှန်ပါ။"}), 404
        cur = conn.execute("""INSERT INTO messages
            (sender_id,receiver_id,body,file_name,stored_name,sent_at)
            VALUES(?,?,?,?,?,?)""",
            (session["user_id"], other_id, body, file_name, stored_name, datetime.utcnow().isoformat()))
        conn.commit()
        msg_id = cur.lastrowid
    return jsonify({"ok": True, "id": msg_id})

@app.get("/uploads/<path:filename>")
@login_required
def uploaded_file(filename):
    # Only logged-in users can access uploaded attachments.
    return send_from_directory(UPLOAD_DIR, filename, as_attachment=False)

@app.get("/api/users")
@login_required
def api_users():
    with db() as conn:
        rows = conn.execute("SELECT id,username FROM users WHERE id != ? ORDER BY username",
                            (session["user_id"],)).fetchall()
    return jsonify([dict(r) for r in rows])

@app.get("/health")
def health():
    return {"status": "ok", "app": "TAANG CHAT"}

@app.get("/logout")
def logout():
    session.clear()
    return redirect(url_for("index"))

@app.errorhandler(413)
def too_large(_):
    return "ဖိုင်အရွယ်အစား 100MB ထက် မကြီးရပါ။", 413

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
