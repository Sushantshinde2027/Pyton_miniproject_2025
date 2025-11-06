import sqlite3

def connect_db():
    conn = sqlite3.connect("students.db")
    cur = conn.cursor()
    cur.execute('''CREATE TABLE IF NOT EXISTS students (
                    roll_no TEXT PRIMARY KEY,
                    name TEXT,
                    cgpa REAL
                )''')
    conn.commit()
    conn.close()

def insert_student(roll, name, cgpa):
    conn = sqlite3.connect("students.db")
    cur = conn.cursor()
    try:
        cur.execute("INSERT INTO students VALUES (?, ?, ?)", (roll, name, cgpa))
        conn.commit()
    except sqlite3.IntegrityError:
        print("Duplicate Roll No ignored.")
    conn.close()

def delete_student(roll):
    conn = sqlite3.connect("students.db")
    cur = conn.cursor()
    cur.execute("DELETE FROM students WHERE roll_no=?", (roll,))
    deleted = cur.rowcount
    conn.commit()
    conn.close()
    return deleted > 0

def fetch_students():
    conn = sqlite3.connect("students.db")
    cur = conn.cursor()
    cur.execute("SELECT * FROM students")
    data = cur.fetchall()
    conn.close()
    return data
