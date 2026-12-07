"""Run on Windows after installing the Flask stack. No real accounts used."""
import re
import pytest
pytest.importorskip('flask')
pytest.importorskip('flask_sqlalchemy')
from app import create_app
from models import db,User

@pytest.fixture
def client(tmp_path):
    app=create_app({'TESTING':True,'SECRET_KEY':'unit-test-only','SQLALCHEMY_DATABASE_URI':'sqlite://','RAW_PATH':tmp_path/'absent.csv','OUTPUT_PATH':tmp_path/'outputs','PROCESSED_PATH':tmp_path/'cleaned.csv'})
    with app.test_client() as c: yield c

def token(response): return re.search(rb'name="csrf_token"[^>]*value="([^"]+)"',response.data).group(1).decode()
def post(c,path,values,form_path=None): return c.post(path,data={**values,'csrf_token':token(c.get(form_path or path))},follow_redirects=True)
def test_protection(client):
    for p in ['/dashboard','/dataset','/visualizations','/research/histogram']:
        r=client.get(p); assert r.status_code==302 and '/login' in r.location
    assert client.post('/register',data={}).status_code==400

def test_account_lifecycle(client):
    email='student@example.com'; password='TestPass123'; data={'email':email,'password':password,'confirm':password}
    assert b'Passwords must match' in post(client,'/register',{**data,'confirm':'different'}).data
    assert b'Account created' in post(client,'/register',data).data
    assert b'Email already registered' in post(client,'/register',data).data
    with client.application.app_context(): assert User.query.filter_by(email=email).first().password!=password
    assert b'Invalid email or password' in post(client,'/login',{'email':email,'password':'wrong'}).data
    assert b'Research overview' in post(client,'/login',{'email':email,'password':password}).data
    assert b'No dataset found' in post(client,'/run-analysis',{},'/dashboard').data
    assert client.get('/logout').status_code==405
    assert b'signed out' in post(client,'/logout',{},'/dashboard').data
    assert client.get('/dashboard').status_code==302
