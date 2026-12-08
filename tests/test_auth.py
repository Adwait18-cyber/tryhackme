from app import db
from app.models import User

def register(client,email="learner@example.com",password="correct horse battery staple"):
    return client.post("/register",data={"email":email,"password":password},follow_redirects=True)

def test_register_stores_argon2_hash(client,app):
    response=register(client); assert response.status_code==200
    with app.app_context():
        user=db.session.scalar(db.select(User).where(User.email=="learner@example.com"))
        assert user is not None and user.password_hash!="" and user.password_hash.startswith("$argon2")

def test_rejects_short_password(client):
    response=register(client,password="short")
    assert b"between 12 and 128" in response.data

def test_duplicate_email_is_handled(client):
    register(client); response=register(client)
    assert b"may already exist" in response.data

def test_login_and_protected_dashboard(client):
    register(client)
    response=client.post("/login",data={"email":"learner@example.com","password":"correct horse battery staple"})
    assert response.status_code==302 and response.headers["Location"].endswith("/dashboard")
    assert b"learner@example.com" in client.get("/dashboard").data

def test_invalid_password_does_not_login(client):
    register(client)
    response=client.post("/login",data={"email":"learner@example.com","password":"incorrect password"},follow_redirects=True)
    assert b"Invalid email or password" in response.data
    assert client.get("/dashboard").status_code==302

def test_logout_clears_session(client):
    register(client); client.post("/login",data={"email":"learner@example.com","password":"correct horse battery staple"})
    response=client.post("/logout")
    assert response.status_code==302 and response.headers["Location"].endswith("/login")
    assert client.get("/dashboard").status_code==302

def test_security_headers_are_present(client):
    response=client.get("/")
    assert response.headers["X-Content-Type-Options"]=="nosniff"
    assert response.headers["X-Frame-Options"]=="DENY"
    assert "Content-Security-Policy" in response.headers
