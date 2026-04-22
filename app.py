from flask import Flask, request, jsonify
import sqlite3

# ✅ Create app FIRST
app = Flask(__name__)

# 🔹 Create Database & Tables
def init_db():
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            password TEXT
        )
    ''')

    # Opportunities table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS opportunities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            duration TEXT,
            start_date TEXT,
            description TEXT,
            skills TEXT,
            category TEXT,
            future TEXT,
            max_applicants INTEGER,
            user_id INTEGER
        )
    ''')

    conn.commit()
    conn.close()

# ✅ Call DB function
init_db()


# 🔹 SIGNUP
@app.route('/signup', methods=['POST'])
def signup():
    data = request.json

    name = data.get('name')
    email = data.get('email')
    password = data.get('password')
    confirm_password = data.get('confirm_password')

    if not name or not email or not password or not confirm_password:
        return jsonify({"error": "All fields required"}), 400

    if password != confirm_password:
        return jsonify({"error": "Passwords do not match"}), 400

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    try:
        cursor.execute(
            "INSERT INTO users (name, email, password) VALUES (?, ?, ?)",
            (name, email, password)
        )
        conn.commit()
    except:
        conn.close()
        return jsonify({"error": "Email already exists"}), 400

    conn.close()
    return jsonify({"message": "User registered successfully"})


# 🔹 LOGIN
@app.route('/login', methods=['POST'])
def login():
    data = request.json

    email = data.get('email')
    password = data.get('password')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE email=? AND password=?", (email, password))
    user = cursor.fetchone()

    conn.close()

    if user:
        return jsonify({
            "message": "Login successful",
            "user": {
                "id": user[0],
                "name": user[1],
                "email": user[2]
            }
        })
    else:
        return jsonify({"error": "Invalid email or password"}), 401


# 🔹 ADD OPPORTUNITY
@app.route('/opportunities', methods=['POST'])
def add_opportunity():
    data = request.json

    name = data.get('name')
    duration = data.get('duration')
    start_date = data.get('start_date')
    description = data.get('description')
    skills = data.get('skills')
    category = data.get('category')
    future = data.get('future')
    max_applicants = data.get('max_applicants')
    user_id = data.get('user_id')

    if not name or not duration or not start_date:
        return jsonify({"error": "Required fields missing"}), 400

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        INSERT INTO opportunities 
        (name, duration, start_date, description, skills, category, future, max_applicants, user_id)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (name, duration, start_date, description, skills, category, future, max_applicants, user_id))

    conn.commit()
    conn.close()

    return jsonify({"message": "Opportunity added successfully"})


# 🔹 VIEW OPPORTUNITIES
@app.route('/opportunities', methods=['GET'])
def get_opportunities():
    user_id = request.args.get('user_id')

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM opportunities WHERE user_id=?", (user_id,))
    rows = cursor.fetchall()

    conn.close()

    result = []
    for row in rows:
        result.append({
            "id": row[0],
            "name": row[1],
            "duration": row[2],
            "start_date": row[3],
            "description": row[4],
            "skills": row[5],
            "category": row[6],
            "future": row[7],
            "max_applicants": row[8]
        })

    return jsonify(result)


# 🔹 UPDATE OPPORTUNITY
@app.route('/opportunity/<int:id>', methods=['PUT'])
def update_opportunity(id):
    data = request.json

    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute('''
        UPDATE opportunities
        SET name=?, duration=?, start_date=?, description=?, skills=?, category=?, future=?, max_applicants=?
        WHERE id=?
    ''', (
        data.get('name'),
        data.get('duration'),
        data.get('start_date'),
        data.get('description'),
        data.get('skills'),
        data.get('category'),
        data.get('future'),
        data.get('max_applicants'),
        id
    ))

    conn.commit()
    conn.close()

    return jsonify({"message": "Updated successfully"})


# 🔹 DELETE OPPORTUNITY
@app.route('/opportunity/<int:id>', methods=['DELETE'])
def delete_opportunity(id):
    conn = sqlite3.connect('database.db')
    cursor = conn.cursor()

    cursor.execute("DELETE FROM opportunities WHERE id=?", (id,))
    conn.commit()

    conn.close()

    return jsonify({"message": "Deleted successfully"})


# 🔹 RUN SERVER
if __name__ == '__main__':
    app.run(debug=True, port=5005)