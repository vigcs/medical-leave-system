import sqlite3
from passlib.context import CryptContext

# Initialize password hashing
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
hashed_password = pwd_context.hash("mysecretpassword")

# Connect to SQLite
conn = sqlite3.connect('medic_form.db')
cursor = conn.cursor()

# Use parameterized query
cursor.execute('''
    INSERT INTO users (username, password_hash, role)
    VALUES (?, ?, ?)
''', ('Admin', hashed_password, 'dba'))

conn.commit()
conn.close()

print("Inserted dean, 3 faculty advisors, and 3 students successfully.")

# import sqlite3

# conn = sqlite3.connect('medic_form.db')
# cursor = conn.cursor()

# cursor.executescript('''
# CREATE TABLE IF NOT EXISTS users (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     username TEXT UNIQUE NOT NULL,
#     password_hash TEXT NOT NULL,
#     role TEXT NOT NULL
# );

# CREATE TABLE IF NOT EXISTS faculty (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     user_id INTEGER NOT NULL,
#     FOREIGN KEY(user_id) REFERENCES users(id)
# );

# CREATE TABLE IF NOT EXISTS students (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     user_id INTEGER NOT NULL,
#     faculty_id INTEGER NOT NULL,
#     class TEXT,
#     semester INTEGER,
#     address TEXT,
#     dob DATE,
#     day_scholar BOOLEAN DEFAULT FALSE,
#     FOREIGN KEY(user_id) REFERENCES users(id),
#     FOREIGN KEY(faculty_id) REFERENCES faculty(id)
# );

# CREATE TABLE IF NOT EXISTS medical_forms (
#     id INTEGER PRIMARY KEY AUTOINCREMENT,
#     student_id INTEGER NOT NULL,
#     file_path TEXT NOT NULL,
#     status TEXT DEFAULT 'submitted',
#     advisor_approved BOOLEAN DEFAULT FALSE,
#     dean_approved BOOLEAN DEFAULT FALSE,
#     submitted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
#     FOREIGN KEY(student_id) REFERENCES students(id)
# );
# ''')


# conn.commit()
# conn.close()
