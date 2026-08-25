
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import sqlite3, os, hashlib, re
from urllib.parse import urlparse
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
DB = os.path.join(BASE, "digisafe.db")
FRONTEND = os.path.join(os.path.dirname(BASE), "frontend")

app = Flask(__name__, static_folder=FRONTEND)
CORS(app)

BLOCKED_KEYWORDS = [
    "porn","xxx","sex","adult","nsfw","casino","bet","poker","gambling",
    "drug","weed","cocaine","omegle","chatroulette","randomchat",
    "freegift","hack","crack","modapk"
]
CATEGORIES = {
    "adult": ["porn","xxx","sex","adult","nsfw"],
    "violence": ["kill","murder","fight","weapon"],
    "toxicity": ["hate","abuse","stupid"],
    "addiction": ["game","play","win","bonus","casino","bet","poker"],
    "education": ["learn","study","course","education","edu"]
}

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init_db():
    c=db()
    c.executescript("""
    CREATE TABLE IF NOT EXISTS users(
      id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL,
      email TEXT UNIQUE NOT NULL, password TEXT NOT NULL,
      created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE IF NOT EXISTS blocked_sites(
      id INTEGER PRIMARY KEY AUTOINCREMENT, website TEXT UNIQUE NOT NULL);
    CREATE TABLE IF NOT EXISTS browsing_history(
      id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL,
      website TEXT NOT NULL, risk_score INTEGER, status TEXT,
      adult INTEGER, violence INTEGER, toxicity INTEGER, addiction INTEGER,
      education INTEGER, created_at TEXT DEFAULT CURRENT_TIMESTAMP);
    """)
    c.commit(); c.close()

def normalize_url(url):
    url=(url or "").strip().lower()
    if not url: return ""
    if not url.startswith(("http://","https://")): url="https://"+url
    host=urlparse(url).hostname or url.split("/")[0]
    return host.removeprefix("www.")

def analyze_website(website):
    text=website.lower()
    scores={}
    for cat, words in CATEGORIES.items():
        scores[cat]=min(100, sum(1 for w in words if w in text)*35)
    blocked = any(w in text for w in BLOCKED_KEYWORDS)
    risk = 100 if blocked else min(95, max(scores.values()) + (10 if "http" in text else 0))
    # Common known safe educational/government patterns
    safe = any(x in text for x in [".edu",".gov",".gov.in"])
    if safe and not blocked: risk=min(risk,8)
    label = "Blocked" if blocked else ("High Risk" if risk>=70 else ("Needs Review" if risk>=35 else "Safe"))
    return {"score":risk,"label":label,**scores}

@app.get("/")
def home():
    return send_from_directory(FRONTEND,"index.html")

# Serve the frontend assets at root-level paths so the app works correctly
# when opened from http://127.0.0.1:5000/ on macOS.
@app.get("/style.css")
def style():
    return send_from_directory(FRONTEND, "style.css", mimetype="text/css")

@app.get("/app.js")
def javascript():
    return send_from_directory(FRONTEND, "app.js", mimetype="application/javascript")

@app.get("/extension/<path:filename>")
def extension_file(filename):
    extension_dir = os.path.join(os.path.dirname(FRONTEND), "extension")
    return send_from_directory(extension_dir, filename)

@app.post("/register")
def register():
    d=request.json or {}; name=d.get("name","").strip(); email=d.get("email","").strip().lower(); pw=d.get("password","")
    if not name or not email or not pw: return jsonify(success=False,message="All fields are required"),400
    hashed=hashlib.sha256(pw.encode()).hexdigest()
    try:
        c=db(); c.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",(name,email,hashed)); c.commit(); c.close()
        return jsonify(success=True,message="Account created")
    except sqlite3.IntegrityError: return jsonify(success=False,message="Email already registered"),409

@app.post("/login")
def login():
    d=request.json or {}; email=d.get("email","").strip().lower(); pw=hashlib.sha256(d.get("password","").encode()).hexdigest()
    c=db(); u=c.execute("SELECT name,email FROM users WHERE email=? AND password=?",(email,pw)).fetchone(); c.close()
    if u: return jsonify(success=True,user=dict(u))
    return jsonify(success=False,message="Invalid email or password"),401

@app.get("/get_blocked_sites")
def get_blocked_sites():
    c=db(); rows=c.execute("SELECT website FROM blocked_sites ORDER BY website").fetchall(); c.close()
    return jsonify([r["website"] for r in rows])

@app.post("/track")
def track():
    d=request.json or {}; email=d.get("email","demo@digisafe.local"); website=normalize_url(d.get("website",""))
    if not website: return jsonify(success=False,message="Website required"),400
    c=db()
    custom=c.execute("SELECT 1 FROM blocked_sites WHERE ? LIKE '%'||website||'%'",(website,)).fetchone()
    analysis=analyze_website(website)
    if custom: analysis["score"]=100; analysis["label"]="Blocked"
    c.execute("""INSERT INTO browsing_history(email,website,risk_score,status,adult,violence,toxicity,addiction,education)
                 VALUES(?,?,?,?,?,?,?,?,?)""",
              (email,website,analysis["score"],analysis["label"],analysis["adult"],analysis["violence"],analysis["toxicity"],analysis["addiction"],analysis["education"]))
    c.commit(); c.close()
    return jsonify(success=True,website=website,status=analysis["label"],details={k:analysis[k] for k in CATEGORIES},score=analysis["score"])

@app.post("/get_history")
def get_history():
    email=(request.json or {}).get("email","")
    c=db(); rows=c.execute("""SELECT website,status,risk_score,adult,violence,toxicity,addiction,education,created_at
                              FROM browsing_history WHERE email=? ORDER BY id DESC LIMIT 100""",(email,)).fetchall(); c.close()
    return jsonify([dict(r) for r in rows])

@app.post("/block_site")
def block_site():
    website=normalize_url((request.json or {}).get("website",""))
    if not website: return jsonify(success=False,message="Website required"),400
    c=db(); c.execute("INSERT OR IGNORE INTO blocked_sites(website) VALUES(?)",(website,)); c.commit(); c.close()
    return jsonify(success=True,message="Website blocked")

@app.post("/unblock_site")
def unblock_site():
    website=normalize_url((request.json or {}).get("website",""))
    c=db(); c.execute("DELETE FROM blocked_sites WHERE website=?",(website,)); c.commit(); c.close()
    return jsonify(success=True,message="Website unblocked")

@app.get("/api/health")
def health(): return jsonify(status="online",platform="macOS-ready",version="3D")

init_db()
if __name__=="__main__":
    print("DigiSafe Nest 3D running at http://127.0.0.1:5000")
    app.run(host="127.0.0.1",port=5000,debug=True)
