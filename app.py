from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ---------------- LOGIN ----------------

users = {
    "admin": "1234",
    "student": "1234",
    "faculty": "1234"
}

@app.route('/')
def home():
    return redirect('/login')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username in users and users[username] == password:
            return redirect('/dashboard')

        return "Invalid login ❌"

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT COUNT(*) FROM students")
    student_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM skills")
    skill_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM stress")
    stress_count = c.fetchone()[0]

    c.execute("SELECT COUNT(*) FROM faculty_absence")
    faculty_count = c.fetchone()[0]

    conn.close()

    return render_template(
        'dashboard.html',
        student_count=student_count,
        skill_count=skill_count,
        stress_count=stress_count,
        faculty_count=faculty_count
    )

# ---------------- AI FUNCTION ----------------

def recommend_skills(interest):
    interest = interest.lower()

    if "ai" in interest or "artificial" in interest:
        return "Python, Machine Learning, Deep Learning, Data Science"

    elif "web" in interest or "website" in interest:
        return "HTML, CSS, JavaScript, React"

    elif "app" in interest or "mobile" in interest:
        return "Flutter, Kotlin, React Native"

    elif "data" in interest:
        return "Python, SQL, Power BI, Data Analytics"

    elif "cyber" in interest:
        return "Cyber Security, Networking, Linux"

    else:
        return "Communication Skills, Problem Solving, Basic Programming"

def stress_advice(level):
    level = level.lower()

    if level == "high":
        return "Take rest, reduce screen time, do meditation, talk to friends"

    elif level == "medium":
        return "Take short breaks, manage schedule, do light exercise"

    else:
        return "Keep consistency, you are doing good 👍"

# ---------------- DATABASE ----------------

def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    # Attendance table
    c.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            present INTEGER DEFAULT 0,
            total INTEGER DEFAULT 0
        )
    ''')

    # Skills table
    c.execute('''
        CREATE TABLE IF NOT EXISTS skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT,
            interest TEXT
        )
    ''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS stress (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        student_name TEXT,
        stress_level TEXT,
        note TEXT
    )
''')

    c.execute('''
    CREATE TABLE IF NOT EXISTS faculty_absence (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        faculty_name TEXT,
        subject TEXT,
        day TEXT
    )
''')

    conn.commit()
    conn.close()

init_db()

# ---------------- ATTENDANCE ----------------

@app.route('/attendance')
def attendance():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM students")
    data = c.fetchall()
    conn.close()

    return render_template('attendance.html', students=data)


@app.route('/add_student', methods=['POST'])
def add_student():
    name = request.form['name']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO students (name, present, total) VALUES (?, 0, 0)", (name,))
    conn.commit()
    conn.close()

    return redirect('/attendance')


@app.route('/mark/<int:id>/<action>')
def mark(id, action):
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    if action == "present":
        c.execute("""
            UPDATE students 
            SET present = present + 1, total = total + 1 
            WHERE id = ?
        """, (id,))
    else:
        c.execute("""
            UPDATE students 
            SET total = total + 1 
            WHERE id = ?
        """, (id,))

    conn.commit()
    conn.close()

    return redirect('/attendance')

# ---------------- SKILLS ----------------

@app.route('/skills')
def skills():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM skills")
    data = c.fetchall()
    conn.close()

    return render_template('skills.html', skills=data)


@app.route('/add_skill', methods=['POST'])
def add_skill():
    name = request.form['name']
    interest = request.form['interest']

    recommended = recommend_skills(interest)

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO skills (student_name, interest) VALUES (?, ?)", (name, interest))
    conn.commit()
    conn.close()

    return f"""
    <h2>Hi {name} 👍</h2>
    <p><b>Your Interest:</b> {interest}</p>
    <h3>Recommended Skills:</h3>
    <p>{recommended}</p>
    <br>
    <a href="/skills">Go Back</a>
    """
@app.route('/stress')
def stress():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("SELECT * FROM stress")
    data = c.fetchall()
    conn.close()

    return render_template('stress.html', stress=data)

@app.route('/add_stress', methods=['POST'])
def add_stress():
    name = request.form['name']
    level = request.form['level']
    note = request.form['note']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute("INSERT INTO stress (student_name, stress_level, note) VALUES (?, ?, ?)",
              (name, level, note))
    conn.commit()
    conn.close()

    advice = stress_advice(level)

    return f"""
    <h2>Stress Recorded 👍</h2>
    <p><b>Name:</b> {name}</p>
    <p><b>Stress Level:</b> {level}</p>
    <p><b>Advice:</b> {advice}</p>
    <br>
    <a href="/stress">Back</a>
    """

@app.route('/timetable')
def timetable():
    return render_template('timetable.html')

@app.route('/faculty')
def faculty():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM faculty_absence")
    data = c.fetchall()

    conn.close()

    return render_template('faculty.html', faculty=data)


@app.route('/add_faculty', methods=['POST'])
def add_faculty():

    faculty_name = request.form['faculty_name']
    subject = request.form['subject']
    day = request.form['day']

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute(
        "INSERT INTO faculty_absence (faculty_name, subject, day) VALUES (?, ?, ?)",
        (faculty_name, subject, day)
    )

    conn.commit()
    conn.close()

    return redirect('/faculty')

@app.route('/freeperiod')
def freeperiod():

    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM faculty_absence")
    faculty = c.fetchall()

    c.execute("SELECT * FROM skills")
    students = c.fetchall()

    conn.close()

    recommendations = []

    for student in students:

        interest = student[2].lower()

        if "ai" in interest:
            skill = "Python, Machine Learning, Data Science"

        elif "sports" in interest:
            skill = "Sports Analytics, Fitness Tracking"

        elif "web" in interest:
            skill = "HTML, CSS, JavaScript"

        else:
            skill = "Communication Skills"

        recommendations.append(
            (student[1], student[2], skill)
        )

    return render_template(
        'freeperiod.html',
        faculty=faculty,
        recommendations=recommendations
    )


# ---------------- RUN ----------------

if __name__ == '__main__':
    app.run(debug=True)