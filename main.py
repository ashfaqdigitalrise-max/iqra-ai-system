from fastapi import FastAPI
import sqlite3
from agents.master_agent import master_agent

app = FastAPI()

conn = sqlite3.connect("database.db", check_same_thread=False)
cursor = conn.cursor()

# Create tables
cursor.execute('''CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY,
    name TEXT,
    roll_no TEXT UNIQUE,
    password TEXT,
    marks INTEGER
)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS fees (
    id INTEGER PRIMARY KEY,
    roll_no TEXT,
    total_fee INTEGER,
    paid INTEGER,
    remaining INTEGER
)''')

conn.commit()

@app.get("/")
def home():
    return {"message": "IQRA AI System Running 🚀"}

@app.get("/chat")
def chat(msg: str):
    return {"reply": master_agent(msg)}

@app.post("/login")
def login(roll_no: str, password: str):
    cursor.execute("SELECT name FROM students WHERE roll_no=? AND password=?", (roll_no, password))
    user = cursor.fetchone()
    if user:
        return {"status": "success", "name": user[0]}
    return {"status": "invalid"}

@app.post("/add_fee")
def add_fee(roll_no: str, total_fee: int, paid: int):
    remaining = total_fee - paid
    cursor.execute("INSERT INTO fees (roll_no, total_fee, paid, remaining) VALUES (?, ?, ?, ?)",
                   (roll_no, total_fee, paid, remaining))
    conn.commit()
    return {"message": "Fee added"}

@app.get("/fee/{roll_no}")
def check_fee(roll_no: str):
    cursor.execute("SELECT total_fee, paid, remaining FROM fees WHERE roll_no=?", (roll_no,))
    data = cursor.fetchone()
    if data:
        return {"total": data[0], "paid": data[1], "remaining": data[2]}
    return {"error": "No fee record"}
