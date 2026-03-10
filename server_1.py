#Author: Mohamed Meeran
import sqlite3, hashlib, datetime, os, time, random,base64,re
from flask import Flask, request, session, g, redirect, send_from_directory, render_template_string, url_for, abort, render_template, flash, make_response,jsonify

DATABASE = 'SSCTF.db'
SECRET_KEY = 'a79b9752e4b503df89b39603910f49de'
name = 'SS CTF'
now = datetime.datetime.today()
date = str(now.year) +'-'+ str(now.month) + '-' + str(now.day)
app = Flask(__name__)
app.config.from_object(__name__)
app.secret_key = SECRET_KEY

def hash_data(data):
    return hashlib.md5(data.encode('ascii')).hexdigest()

def connect_db():
    return sqlite3.connect(app.config['DATABASE'])

def init_db():
    with connect_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS img (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            link TEXT,
            author TEXT,
            date TEXT
        );
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            feedback TEXT,
            author TEXT,
            date TEXT
        );
        CREATE TABLE IF NOT EXISTS users (
            email TEXT,
            password TEXT,
            role TEXT
        );
        CREATE TABLE IF NOT EXISTS test_users (
            email TEXT,
            password TEXT
        );
        """)
        db.commit()

@app.before_request
def before_request():
    g.db = connect_db()
    g.request_start_time = time.time()
    g.request_time = lambda: "%.5fs" % (time.time() - g.request_start_time)

@app.teardown_request
def teardown_request(exception):
    db = getattr(g, 'db', None)
    if db is not None:
        db.close()

@app.errorhandler(404)
def not_found(e):
    return "404 Not Found", 404

@app.route('/')
@app.route('/home')
def index():
    cur = g.db.execute('SELECT id, feedback, author, date FROM comments ORDER BY id DESC LIMIT 8')
    entries = [dict(id=row[0], feedback=row[1], author=row[2], d=row[3]) for row in cur.fetchall()]
    return render_template('index.html', entries=entries, Name=name)
   
@app.route('/image')
def img_list():
    role = session.get('role', 'guest')
    if role in ["guest", "user"]:
        return jsonify(error="Access denied. Guard login required."), 403
    if role == "guard":
        cur = g.db.execute("SELECT id, link FROM img WHERE id IN (3,4)")
        entries = [dict(id=row[0], link=row[1]) for row in cur.fetchall()]
        return render_template('img.html', entries=entries, Name=name)
    if role == "admin":
        cur = g.db.execute("SELECT id, link FROM img")
        entries = [dict(id=row[0], link=row[1]) for row in cur.fetchall()]
        return render_template('img.html', entries=entries, Name=name)

@app.route('/img/<id>')
def idimg(id):
    role = session.get('role', 'guest')
    if role not in ["guard", "admin"]:
        return jsonify(error="Access denied. Guard login required."), 403
    if role == "guard" and id in ["1", "2"]:
        return jsonify(error="Only admin can view this image"), 403
    cur = g.db.execute("SELECT id, link FROM img WHERE id = ?", (id,))
    entries = [dict(id=row[0], link=row[1]) for row in cur.fetchall()]
    return render_template('image.html', entries=entries, Name=name)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        if not email or not password:
            return render_template('login.html',error='Email and password required')
        if not re.fullmatch(r"[a-z]+", password):
            return render_template('login.html', error='Only lowercase characters should be used for password!')
        if len(password)!=12:
            return render_template('login.html', error='Length of password should be 12!')
        password = hash_data(password)
        cur = g.db.execute("SELECT email, password, role FROM users WHERE email=? AND password=?", (email, password))
        user = cur.fetchone()
        if user:
            session['user'] = user[0]
            session['role'] = user[2]
            resp = make_response(redirect(url_for('index')))
            flash('Login Success!')
            return resp
        else:
            return render_template('login.html', error='Email or password incorrect!')
    return render_template('login.html', error=error)

@app.route('/admin')
def users():
    cur = g.db.execute("select email,password from test_users")
    a = cur.fetchall()
    users = [dict(username=row[0],password=row[1]) for row in a]
    return render_template('users.html',users=users,Name=name)
  
@app.route('/ankygzj')
def hidden_passcode():
    resp = make_response("Here is the passcode: 74b7057b")
    return resp
    
def hopper_hash(s,rotation):
    res = s
    for _ in range(rotation):
        res = hashlib.md5(res.encode()).hexdigest()
    return res
    
def vuln_pass(s):
    result = ''
    for i in range(0, len(s), 4):
        block = s[i:i+4]
        rotation = random.randint(50,100)
        hashed = hopper_hash(block,rotation)
        result += hashed
    return result
        
@app.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('role', None)
    flash('You were logged out')
    resp = make_response(redirect(url_for('index')))
    return resp

if __name__ == '__main__':
    try:
        os.remove(DATABASE)
    except OSError:
        pass
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS img (id INTEGER PRIMARY KEY AUTOINCREMENT, link TEXT, author TEXT, date TEXT)")
    image_files = [
        ('1.jpg', 'Meeran'),
        ('2.jpg', 'Meeran'),
        ('3.jpg', 'Meeran'),
        ('4.jpg', 'Meeran')
    ]
    for image_file, author in image_files:
        c.execute("INSERT INTO img (link, author, date) VALUES (?, ?, ?)",
                  (image_file, author, str(date)))
    c.execute("CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY AUTOINCREMENT, feedback TEXT, author TEXT, date TEXT)")
    c.execute("INSERT INTO comments (feedback, author, date) VALUES (?, ?, ?)",
              ('Email me for contributions. Gifts will be provided as token of appreciation', 'Meeran', '2026-02-14'))
    c.execute("INSERT INTO comments (feedback, author, date) VALUES (?, ?, ?)",
              ('Can some one help to comment something as I would like to check if it is working', 'Meeran', '2026-02-28'))
    c.execute("INSERT INTO comments (feedback, author, date) VALUES (?, ?, ?)", ('Each 4-character chunk of the password takes a spin somewhere between 50 to 100 times', 'Meeran', '2026-03-02')) 
    c.execute("INSERT INTO comments (feedback, author, date) VALUES (?, ?, ?)",
              ('No more bug issues reported', 'Meeran', '2026-03-02'))

    c.execute("CREATE TABLE IF NOT EXISTS users (email TEXT, password TEXT, role TEXT)")
    guard_hash = hash_data("developerbug")
    c.execute("INSERT INTO users (email, password, role) VALUES (?, ?, ?)", ('guard@meeran.com', guard_hash, 'guard'))
    c.execute("CREATE TABLE IF NOT EXISTS test_users (email TEXT, password TEXT)")
    vuln_hash = vuln_pass("developerbug")
    c.execute("INSERT INTO test_users (email, password) VALUES (?, ?)", ('guard@meeran.com', vuln_hash))
    conn.commit()
    conn.close()

    app.run(host='0.0.0.0', port=80, threaded=True, use_reloader=False)
