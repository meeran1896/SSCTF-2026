#Author: Mohamed Meeran
import sqlite3, hashlib, datetime, os, time, random, string, socket, subprocess
from flask import Flask, request, session, g, redirect, send_from_directory, render_template_string, url_for, abort, render_template, flash, make_response,jsonify

DATABASE = '/home/ctf-user/server/SSCTF.db'
SECRET_KEY = 'System Security'
name = 'SS CTF'
now = datetime.datetime.today()
date = str(now.year) +'-'+ str(now.month) + '-' + str(now.day)

app = Flask(__name__)
app.config.from_object(__name__)
app.secret_key = SECRET_KEY
BASE_DIR = os.path.abspath("/home/ctf-user/server/downloads")

HTML = """
<h2>📂 Available Files</h2>
<ul>
{% for f in files %}
  <li><a href="/download/{{ f }}">{{ f }}</a></li>
{% endfor %}
</ul>
"""

def hash_data(data):
    return hashlib.md5(data.encode('ascii')).hexdigest()
    
def generate_random_password():
    with open("/home/ctf-user/server/dictionary", "r") as f:
        password_list = f.read().splitlines()
    random_password = random.choice(password_list)
    return random_password
    
def generate_strong_password():
    characters = string.ascii_letters + string.digits + string.punctuation
    strong_password = ''.join(random.choice(characters) for i in range(20))
    return strong_password

def get_ip_address():
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.connect(("8.8.8.8", 80))
    return s.getsockname()[0] 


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
            username TEXT,
            password TEXT
        );
        CREATE TABLE IF NOT EXISTS test_passwords (
            password TEXT
        );
        """)
        db.commit()

@app.before_request
def before_request():
    g.db = connect_db()
    g.ip_addr = get_ip_address()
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
def img():
    cur = g.db.execute("select id,link from img order by id desc")
    a = cur.fetchall()
    entries = [dict(id=row[0],link=row[1]) for row in a]
    return render_template('img.html',entries=entries,Name=name)

@app.route('/passwords')
def passwords():
    resp = make_response("You do not have access to view this page")
    resp.set_cookie('access','denied')
    if request.cookies.get('access') == 'granted':
        cur = g.db.execute("select password from test_passwords")
        a = cur.fetchall()
        users = [dict(password=row[0]) for row in a]
        resp = make_response(render_template('users.html',users=users,Name=name),301)
    return resp
    
@app.route('/img/<id>')
def idimg(id):
    cur = g.db.execute("select id,link,author from img where id = %s" %id)
    a = cur.fetchall()
    entries = [dict(id=row[0],link=row[1],author=row[2]) for row in a]
    links = [entry['link'] for entry in entries]
    return render_template('image.html',entries=entries,Name=name)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        if not username or not password:
            return render_template("login.html", error="Username or password incorrect")
        password_hash = hash_data(password)
        cur = g.db.execute("SELECT username, password FROM users WHERE username=?", (username,))
        user = cur.fetchone()
        valid = False
        if user and user[1] == password_hash:
            valid = True
        base = random.randint(30,70)
        if valid:
            base+=80
        session['pad'] = os.urandom(base)
        if valid:
            session['user'] = username
            return render_template("login.html", message="Login is sucessful!")
        return render_template("login.html",error="Username or password incorrect")
    return render_template('login.html', error=error)

FLAG = "SSCTF{H1d33n_CGI_50uND}"
def get_flag():
    return FLAG

@app.route('/cgi-bin')
def cgi_bin():
    flag = get_flag()
    resp = make_response("Welcome to CGI")
    resp.headers['X-Secret-Flag'] = flag
    return resp

def command(cmd):
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, shell=True)
    (out, err) = proc.communicate()
    return out

@app.route('/website')
def web():
    site=request.args.get('u')
    return command('curl {}'.format(site))

@app.route('/easter_bunny_secret_burrow')
def secret_location():
    if "user" not in session or session["user"] != "admin":
        return "403 Forbidden — only admin can acess this page", 403
    return render_template('admin.html',Name=name)
    
@app.route("/dev")
def dev():
    if "user" not in session or session["user"] != "meeran":
        return "403 Forbidden — only meeran can acess this page", 403
    try:
        files = os.listdir(BASE_DIR)
        files = [f for f in files if os.path.isfile(os.path.join(BASE_DIR, f))]
    except:
        files = []
    return render_template_string(HTML, files=files)
 
@app.route("/download/<path:filename>")
def download_file(filename):
    if "user" not in session or session["user"] != "meeran":
        return "403 Forbidden — only meeran can download files", 403
    safe_path = os.path.abspath(os.path.join(BASE_DIR, filename))
    if not safe_path.startswith(BASE_DIR):
        abort(403)
    if not os.path.isfile(safe_path):
        abort(404)
    return send_from_directory(BASE_DIR, filename, as_attachment=True)

        
@app.route('/logout')
def logout():
    session.pop('user', None)
    flash('You were logged out')
    resp = make_response(redirect(url_for('index')))
    return resp

if __name__ == '__main__':
    try:
        os.remove(DATABASE)
    except OSError:
        pass
    usernames = ['meeran','alice','bob','eve','daisuke','DSO','CSD','SSCTF']
    passwords = []
    for username in usernames:
        passwords.append(hash_data(generate_random_password()))
    admin_hash = hash_data(generate_strong_password())
    with open("/home/ctf-user/server/dictionary", "r") as f:
        test_passwords = [line.strip() for line in f]
    conn = sqlite3.connect(DATABASE)
    c = conn.cursor()
    c.execute("CREATE TABLE IF NOT EXISTS img (id INTEGER PRIMARY KEY AUTOINCREMENT, link TEXT, author TEXT, date TEXT)")
    image_files = [
        ('1.jpg', 'meeran'),
        ('2.jpg', 'meeran'),
        ('3.jpg', 'meeran'),
        ('4.jpg', 'meeran')
    ]
    for image_file, author in image_files:
        c.execute("INSERT INTO img (link, author, date) VALUES (?, ?, ?)",
                  (image_file, author, str(date)))
    c.execute("CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY AUTOINCREMENT, feedback TEXT, author TEXT, date TEXT)")
    c.execute("INSERT INTO comments (feedback, author, date) VALUES (?, ?, ?)",
              ('Email me for contributions. Gifts will be provided as token of appreciation', 'Meeran', '2025-06-26'))
    c.execute("INSERT INTO comments (feedback, author, date) VALUES (?, ?, ?)",
              ('Can some one help to comment something as I would like to check if it is working', 'Meeran', '2025-07-26'))
    c.execute("create table if not exists users(username text, password text) ")
    for username_variable, password_variable in zip(usernames, passwords):
    	c.execute("INSERT INTO users (username, password) VALUES (?, ?)",(str(username_variable), str(password_variable)))
    c.execute("INSERT INTO users (username, password) VALUES (?, ?)",("admin", str(admin_hash)))
    c.execute("create table if not exists test_passwords(password text) ")
    for pw in test_passwords:
        if pw:
            c.execute("INSERT INTO test_passwords (password) VALUES (?)", (pw,))
    conn.commit()
    conn.close()
    app.config.update(SESSION_COOKIE_HTTPONLY=False)
    app.run(host='0.0.0.0', port=80, threaded=True, use_reloader=False)
