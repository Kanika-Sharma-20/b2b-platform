from flask import Flask, request, jsonify, render_template, session, redirect
import sqlite3, math

app = Flask(__name__)
app.secret_key = "secret"

# ---------------- DB INIT ----------------
def init_db():
    conn = sqlite3.connect("waste.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE IF NOT EXISTS listings(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        company TEXT,
        type TEXT,
        material TEXT,
        quantity REAL,
        city TEXT,
        lat REAL,
        lon REAL,
        price REAL
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS transactions(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        seller TEXT,
        buyer TEXT,
        material TEXT,
        quantity REAL,
        status TEXT
    )
    """)

    c.execute("""
    CREATE TABLE IF NOT EXISTS impact(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        material TEXT,
        quantity REAL,
        co2 REAL
    )
    """)

    conn.commit()
    conn.close()

init_db()

# ---------------- USERS ----------------
users = {
    "admin": {"password": "admin123", "role": "admin"},
    "user": {"password": "user123", "role": "user"}
}

# ---------------- DISTANCE ----------------
def haversine(lat1, lon1, lat2, lon2):
    R = 6371
    dlat = math.radians(lat2-lat1)
    dlon = math.radians(lon2-lon1)

    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1-a))

# ---------------- SCORE ----------------
def score(w, c):
    s = 0

    if w["material"] in c["material"]:
        s += 40

    dist = haversine(w["lat"], w["lon"], c["lat"], c["lon"])
    s += max(0, 40 - dist)

    if w["city"] == c["city"]:
        s += 20

    s += max(0, 20 - c["price"])

    return round(s,2)

# ---------------- AUTH ----------------
@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        if u in users and users[u]["password"] == p:
            session["user"] = u
            session["role"] = users[u]["role"]
            return redirect("/")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")

# ---------------- HOME ----------------
@app.route("/")
def home():
    if "user" not in session:
        return redirect("/login")
    return render_template("index.html")

# ---------------- ADD LISTING ----------------
@app.route("/add", methods=["POST"])
def add():
    data = request.json

    conn = sqlite3.connect("waste.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO listings (company,type,material,quantity,city,lat,lon,price)
    VALUES (?,?,?,?,?,?,?,?)
    """, (
        data["company"], data["type"], data["material"],
        data["quantity"], data["city"], data["lat"], data["lon"], data["price"]
    ))

    conn.commit()
    conn.close()

    return jsonify({"msg":"Listing Added ✅"})

# ---------------- MATCH ----------------
@app.route("/match", methods=["POST"])
def match():

    data = request.json

    conn = sqlite3.connect("waste.db")
    c = conn.cursor()

    c.execute("SELECT * FROM listings WHERE type='demand'")
    rows = c.fetchall()

    conn.close()

    waste = {
        "material": data["material"].lower(),
        "city": data["city"].lower(),
        "lat": float(data["lat"]),
        "lon": float(data["lon"])
    }

    results = []

    for r in rows:
        comp = {
            "company": r[1],
            "material": r[3],
            "lat": r[6],
            "lon": r[7],
            "price": r[8],
            "city": r[5]
        }

        sc = score(waste, comp)

        results.append({
            "company": comp["company"],
            "score": sc,
            "city": comp["city"],
            "price": comp["price"]
        })

    results.sort(key=lambda x: x["score"], reverse=True)

    return jsonify(results[:3])

# ---------------- DEAL ----------------
@app.route("/deal", methods=["POST"])
def deal():

    data = request.json

    conn = sqlite3.connect("waste.db")
    c = conn.cursor()

    c.execute("""
    INSERT INTO transactions (seller,buyer,material,quantity,status)
    VALUES (?,?,?,?,?)
    """, (
        data["seller"], data["buyer"],
        data["material"], data["quantity"], "completed"
    ))

    co2 = data["quantity"] * 2.5

    c.execute("""
    INSERT INTO impact (material,quantity,co2)
    VALUES (?,?,?)
    """, (data["material"], data["quantity"], co2))

    conn.commit()
    conn.close()

    return jsonify({"msg":"Deal Completed 🚀"})

# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():

    conn = sqlite3.connect("waste.db")
    c = conn.cursor()

    c.execute("SELECT SUM(quantity), SUM(co2) FROM impact")
    data = c.fetchone()

    conn.close()

    return render_template("dashboard.html", data=data)

# ---------------- ADMIN ----------------
@app.route("/admin")
def admin():

    if session.get("role") != "admin":
        return "Access Denied ❌"

    conn = sqlite3.connect("waste.db")
    c = conn.cursor()

    c.execute("SELECT * FROM transactions")
    data = c.fetchall()

    conn.close()

    return render_template("admin.html", data=data)

if __name__ == "__main__":
    app.run(debug=True)