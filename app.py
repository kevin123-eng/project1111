from flask import Flask, render_template, request, session, redirect, url_for
import csv, os

app = Flask(__name__)
app.secret_key = 'school_system_secret'
DATA_DIR = 'data'
USERS_FILE = os.path.join(DATA_DIR, 'users.csv')
RECORDS_FILE = os.path.join(DATA_DIR, 'records.csv')

# Helper to read CSV files
def get_data(file):
    if not os.path.exists(file): return []
    with open(file, 'r', encoding='utf-8') as f: return list(csv.DictReader(f))

@app.route('/')
def index(): return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        users = {row['username']: row for row in get_data(USERS_FILE)}
        uid, pwd = request.form.get('uid'), request.form.get('pwd')
        if uid in users and users[uid]['password'] == pwd:
            session.update({'user': uid, 'role': users[uid]['role']})
            return redirect(url_for('dashboard'))
    return render_template('login.html')

@app.route('/dashboard')
def dashboard():
    users = {row['username']: row for row in get_data(USERS_FILE)}
    records = get_data(RECORDS_FILE)
    role = session.get('role')
    user = session.get('user')
    
    if role == 'admin': return render_template('admin.html', users=users)
    if role == 'teacher': return render_template('teacher.html', subject=users[user]['subject'], records=records, students=[u for u in users.values() if u['role']=='student'])
    if role == 'student': return render_template('student.html', user=user, records=records, info=users[user])
    return redirect(url_for('login'))

@app.route('/post_data', methods=['POST'])
def post_data():
    with open(RECORDS_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([request.form.get('student'), session.get('user'), request.form.get('subject'), 
                         request.form.get('grade', 'N/A'), request.form.get('status', 'N/A'), request.form.get('class_grade')])
    return redirect(url_for('dashboard'))

if __name__ == '__main__':
    if not os.path.exists(DATA_DIR): os.makedirs(DATA_DIR)
    app.run(debug=True)