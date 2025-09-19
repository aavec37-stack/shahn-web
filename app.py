
from flask import Flask, request, jsonify, render_template_string, redirect, url_for, session
import sqlite3, os

app = Flask(__name__)
app.secret_key = "supersecretkey"

DB_PATH = os.path.join(os.path.dirname(__file__), "shahn.db")

ADMIN_ID = "3100317"
ADMIN_PASS = "aymen2025"

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        user = request.form.get("user")
        password = request.form.get("password")
        if user == ADMIN_ID and password == ADMIN_PASS:
            session["admin"] = True
            return redirect(url_for("admin"))
        return "❌ خطأ في المعرف أو كلمة المرور"
    return '''<form method="post">
        <input name="user" placeholder="ID"><br>
        <input type="password" name="password" placeholder="Password"><br>
        <button type="submit">دخول</button>
    </form>'''

@app.route("/admin")
def admin():
    if not session.get("admin"):
        return redirect(url_for("login"))
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT id, game, phone, package, screenshot, status, created_at FROM orders ORDER BY created_at DESC")
    rows = c.fetchall()
    conn.close()
    html = "<h2>لوحة الطلبات</h2><table border=1><tr><th>ID</th><th>اللعبة</th><th>الهاتف</th><th>الباقة</th><th>صورة</th><th>الحالة</th><th>إجراءات</th></tr>"
    for r in rows:
        html += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td><td>{r[5]}</td>"
        html += f"<td><a href='/update/{r[0]}/✔️'>✔️</a> | <a href='/update/{r[0]}/❌'>❌</a></td></tr>"
    html += "</table>"
    return html

@app.route("/update/<int:order_id>/<status>")
def update(order_id, status):
    if not session.get("admin"):
        return redirect(url_for("login"))
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
    conn.commit()
    conn.close()
    return redirect(url_for("admin"))

@app.route("/order", methods=["POST"])
def order():
    data = request.json
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO orders (game, phone, package, screenshot) VALUES (?, ?, ?, ?)", 
              (data["game"], data["phone"], data["package"], data.get("screenshot", "")))
    conn.commit()
    conn.close()
    return jsonify({"message": "تم تسجيل طلبك بنجاح"}), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
