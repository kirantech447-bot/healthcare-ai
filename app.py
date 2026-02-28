from flask import Flask, render_template, request, redirect, session
import pickle
import sqlite3

app = Flask(__name__)
app.secret_key = "healthcare_secret"

model = pickle.load(open("health_model.pkl","rb"))

def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS records(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        age INTEGER,
        bp INTEGER,
        sugar INTEGER,
        heart_rate INTEGER,
        result TEXT
    )
    """)

    conn.commit()
    conn.close()

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method=="POST":
        name=request.form["name"]
        email=request.form["email"]
        password=request.form["password"]

        conn=sqlite3.connect("database.db")
        cursor=conn.cursor()
        cursor.execute("INSERT INTO users(name,email,password) VALUES(?,?,?)",
                       (name,email,password))
        conn.commit()
        conn.close()
        return redirect("/login")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form["email"]
        password=request.form["password"]

        conn=sqlite3.connect("database.db")
        cursor=conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email=? AND password=?",
                       (email,password))
        user=cursor.fetchone()
        conn.close()

        if user:
            session["user_id"]=user[0]
            return redirect("/dashboard")
    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user_id" in session:
        return render_template("dashboard.html")
    return redirect("/login")

@app.route("/predict", methods=["POST"])
def predict():
    age=int(request.form["age"])
    bp=int(request.form["bp"])
    sugar=int(request.form["sugar"])
    heart_rate=int(request.form["heart_rate"])

    prediction=model.predict([[age,bp,sugar,heart_rate]])

    result="High Risk - Consult Doctor" if prediction[0]==1 else "Low Risk - Healthy"

    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()
    cursor.execute("INSERT INTO records(user_id,age,bp,sugar,heart_rate,result) VALUES(?,?,?,?,?,?)",
                   (session["user_id"],age,bp,sugar,heart_rate,result))
    conn.commit()
    conn.close()

    return render_template("result.html",result=result)

@app.route("/history")
def history():
    conn=sqlite3.connect("database.db")
    cursor=conn.cursor()
    cursor.execute("SELECT age,bp,sugar,heart_rate,result FROM records WHERE user_id=?",
                   (session["user_id"],))
    data=cursor.fetchall()
    conn.close()
    return render_template("history.html",data=data)

if __name__=="__main__":
    init_db()
    app.run(debug=True)