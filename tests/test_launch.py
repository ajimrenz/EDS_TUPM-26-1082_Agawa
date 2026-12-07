import re
import sqlite3
import pytest
pytest.importorskip('flask')
pytest.importorskip('flask_sqlalchemy')
from app import create_app

@pytest.fixture
def client(tmp_path):
    app=create_app({'TESTING':True,'SECRET_KEY':'unit-test-only','SQLALCHEMY_DATABASE_URI':'sqlite://','ANALYTICS_PATH':tmp_path/'analytics.sqlite3'})
    with app.test_client() as c: yield c

def token(c):
    return re.search(rb'name="csrf_token"[^>]*value="([^"]+)"',c.get('/privacy').data).group(1).decode()

def test_public_pages(client):
    for path in ('/','/privacy','/terms','/methodology','/robots.txt','/sitemap.xml','/static/images/favicon.svg','/static/images/social-preview.jpg'):
        assert client.get(path).status_code==200
    assert client.get('/missing').status_code==404
    assert b'Page not found' in client.get('/missing').data
    assert b'pending instructor approval' not in client.get('/').data
    assert b'/dashboard' not in client.get('/sitemap.xml').data
    assert b'Content-Security-Policy' in client.get('/').headers

def test_optional_analytics(client):
    p=client.application.config['ANALYTICS_PATH']
    client.get('/'); assert not p.exists()
    assert client.post('/cookie-preferences',data={'choice':'analytics'}).status_code==400
    assert client.post('/cookie-preferences',data={'choice':'analytics','csrf_token':token(client)}).status_code==302
    client.get('/')
    with sqlite3.connect(p) as c: assert c.execute("SELECT views FROM page_counts WHERE page='home'").fetchone()==(1,)
    client.post('/cookie-preferences',data={'choice':'essential','csrf_token':token(client)})
    client.get('/')
    with sqlite3.connect(p) as c: assert c.execute("SELECT views FROM page_counts WHERE page='home'").fetchone()==(1,)

def test_rate_limit(client):
    t=token(client)
    for _ in range(10):
        assert client.post('/login',data={'email':'','password':'','csrf_token':t}).status_code==200
    assert client.post('/login',data={'email':'','password':'','csrf_token':t}).status_code==429

def test_https_redirect(client):
    client.application.config['PUBLIC_ORIGIN']='https://example.com'
    r=client.get('/privacy')
    assert r.status_code==308 and r.location=='https://example.com/privacy'
    assert client.get('/privacy',base_url='https://example.com').headers['Strict-Transport-Security']
