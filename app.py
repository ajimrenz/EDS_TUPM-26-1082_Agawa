"""AgriFlux: adapted from the original Activity 10 account and route structure."""
import os,json,secrets,threading,hashlib,sqlite3,time
from collections import defaultdict, deque
from datetime import date
from contextlib import closing
from urllib.parse import urlsplit
from xml.sax.saxutils import escape
from pathlib import Path
import pandas as pd
from flask import Flask,render_template,redirect,url_for,request,flash,send_from_directory,abort,make_response
from flask_login import LoginManager,login_user,login_required,logout_user,current_user
from flask_wtf.csrf import CSRFProtect,CSRFError
from sqlalchemy.exc import IntegrityError
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.security import generate_password_hash,check_password_hash
from models import db,User
from forms import RegisterForm,LoginForm
from analysis.pipeline import run_analysis,DataError,UNITS
ROOT=Path(__file__).resolve().parent
OUTPUT=ROOT/'outputs'; RAW=ROOT/'data/raw/azmet_daily.csv'; LOCK=threading.Lock()
FILES={'histogram':'static/histogram.png','heatmap':'static/heatmap.png','boxplot':'static/boxplot.png','trend':'animations/trend.html','monthly':'animations/monthly.html','cleaned':'tables/cleaned.csv','descriptive':'tables/descriptive.csv','groups':'tables/groups.csv','correlation':'tables/correlation.csv','summary':'tables/summary.json'}

def create_app(test_config=None):
    app=Flask(__name__,instance_relative_config=True)
    Path(app.instance_path).mkdir(parents=True,exist_ok=True)
    key=os.getenv('AGRIFLUX_SECRET_KEY')
    if not key:
        p=Path(app.instance_path)/'secret.key'
        if not p.exists():
            try:
                with p.open('x',encoding='utf-8') as f: f.write(secrets.token_hex(32))
            except FileExistsError: pass
        key=p.read_text().strip()
    app.config.update(SECRET_KEY=key,SQLALCHEMY_DATABASE_URI='sqlite:///app.db',SQLALCHEMY_TRACK_MODIFICATIONS=False,SESSION_COOKIE_HTTPONLY=True,SESSION_COOKIE_SAMESITE='Lax',MAX_CONTENT_LENGTH=1024*1024,RAW_PATH=RAW,OUTPUT_PATH=OUTPUT,PROCESSED_PATH=ROOT/'data/processed/cleaned.csv')
    origin=os.getenv('AGRIFLUX_PUBLIC_ORIGIN','').rstrip('/')
    if origin:
        parsed=urlsplit(origin)
        if parsed.scheme!='https' or not parsed.hostname or parsed.username or parsed.password or parsed.path or parsed.query or parsed.fragment:
            raise ValueError('AGRIFLUX_PUBLIC_ORIGIN must be an HTTPS origin without a path.')
        app.config.update(SESSION_COOKIE_SECURE=True,TRUSTED_HOSTS=[parsed.hostname])
        if os.getenv('AGRIFLUX_TRUST_PROXY')=='1': app.wsgi_app=ProxyFix(app.wsgi_app,x_proto=1)
    app.config.update(PUBLIC_ORIGIN=origin,ANALYTICS_PATH=Path(app.instance_path)/'analytics.sqlite3',RATE_LIMIT_ENABLED=True)
    if test_config: app.config.update(test_config)
    attempts={}; limiter_lock=threading.Lock()
    public_pages={'home','about','privacy','terms'}
    @app.before_request
    def enforce_https_and_limits():
        if app.config['PUBLIC_ORIGIN'] and not request.is_secure:
            return redirect(app.config['PUBLIC_ORIGIN']+request.full_path.rstrip('?'),code=308)
        if not app.config['RATE_LIMIT_ENABLED'] or request.method!='POST' or request.endpoint not in ('login','register'):
            return None
        now=time.monotonic(); key=(request.remote_addr or 'unknown',request.endpoint)
        with limiter_lock:
            for k in list(attempts):
                while attempts[k] and attempts[k][0]<=now-300: attempts[k].popleft()
                if not attempts[k]: del attempts[k]
            if key not in attempts and len(attempts)>=4096:
                return render_template('error.html',message='The service is busy. Try again shortly.'),429
            bucket=attempts.setdefault(key,deque())
            if len(bucket)>=10:
                response=make_response(render_template('error.html',message='Too many account requests. Please try again in a few minutes.'),429)
                response.headers['Retry-After']='300'; return response
            bucket.append(now)
    @app.context_processor
    def site_context():
        origin=app.config['PUBLIC_ORIGIN']
        choice=request.cookies.get('agriflux_preferences')
        return dict(show_cookie_notice=choice not in ('essential','analytics'),analytics_enabled=choice=='analytics',social_image_url=origin+url_for('static',filename='images/social-preview.jpg'),canonical_url=origin+request.path if origin and request.endpoint in public_pages else '')
    @app.route('/privacy')
    def privacy(): return render_template('privacy.html')
    @app.route('/terms')
    def terms(): return render_template('terms.html')
    @app.route('/cookie-preferences',methods=['POST'])
    def cookie_preferences():
        choice=request.form.get('choice')
        if choice not in ('essential','analytics'): abort(400)
        response=make_response(redirect(url_for('privacy')+'#cookie-preferences'))
        response.set_cookie('agriflux_preferences',choice,max_age=180*24*3600,httponly=True,samesite='Lax',secure=app.config['SESSION_COOKIE_SECURE'])
        return response
    @app.route('/robots.txt')
    def robots():
        text='User-agent: *\nDisallow: /dashboard\nDisallow: /dataset\nDisallow: /visualizations\nDisallow: /research/\nDisallow: /login\nDisallow: /register\nDisallow: /signed-out\nDisallow: /students\nDisallow: /run-analysis\nDisallow: /logout\nDisallow: /cookie-preferences\n'
        if app.config['PUBLIC_ORIGIN']: text+='Sitemap: '+app.config['PUBLIC_ORIGIN']+'/sitemap.xml\n'
        return text,200,{'Content-Type':'text/plain; charset=utf-8'}
    @app.route('/sitemap.xml')
    def sitemap():
        origin=app.config['PUBLIC_ORIGIN'] or request.host_url.rstrip('/')
        urls=[origin+url_for(e) for e in sorted(public_pages)]
        return '<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join('<url><loc>'+escape(u)+'</loc></url>' for u in urls)+'</urlset>',200,{'Content-Type':'application/xml; charset=utf-8'}
    db.init_app(app); CSRFProtect(app); lm=LoginManager(app); lm.login_view='login'; lm.login_message='Please sign in to view research results.'
    @lm.user_loader
    def load_user(user_id):
        try: return db.session.get(User,int(user_id))
        except (TypeError,ValueError): return None
    def cached():
        p=Path(app.config['OUTPUT_PATH'])/'tables/summary.json'; raw=Path(app.config['RAW_PATH'])
        if not p.is_file() or not raw.is_file(): return None
        try:
            result=json.loads(p.read_text(encoding='utf-8'))
            if result['source_sha256']!=hashlib.sha256(raw.read_bytes()).hexdigest(): return None
            if not all((Path(app.config['OUTPUT_PATH'])/f).is_file() for f in FILES.values()): return None
            return result
        except (OSError,ValueError,KeyError): return None
    def table(name):
        p=Path(app.config['OUTPUT_PATH'])/'tables'/name
        return pd.read_csv(p).round(3).fillna('N/A')
    @app.after_request
    def security(response):
        response.headers['X-Content-Type-Options']='nosniff'; response.headers['X-Frame-Options']='SAMEORIGIN'; response.headers['Referrer-Policy']='same-origin'
        response.headers['Permissions-Policy']='camera=(), microphone=(), geolocation=()'
        if app.config['PUBLIC_ORIGIN'] and request.is_secure: response.headers['Strict-Transport-Security']='max-age=31536000'
        if request.endpoint=='asset':
            response.headers['X-Robots-Tag']='noindex, nofollow'
        else:
            response.headers['Content-Security-Policy']="default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-src 'self'; object-src 'none'; base-uri 'self'; form-action 'self'; frame-ancestors 'self'"
        if request.endpoint=='static': response.headers['Cache-Control']='public, max-age=86400'
        else: response.headers['Cache-Control']='no-store'
        if request.method=='GET' and request.endpoint in public_pages and response.status_code==200 and request.cookies.get('agriflux_preferences')=='analytics':
            try:
                with closing(sqlite3.connect(app.config['ANALYTICS_PATH'],timeout=1)) as conn, conn:
                    conn.execute('CREATE TABLE IF NOT EXISTS page_counts (day TEXT, page TEXT, views INTEGER NOT NULL, PRIMARY KEY(day,page))')
                    conn.execute('INSERT INTO page_counts VALUES (?,?,1) ON CONFLICT(day,page) DO UPDATE SET views=views+1',(date.today().isoformat(),request.endpoint))
            except sqlite3.Error: app.logger.warning('Optional aggregate analytics unavailable.')
        return response
    @app.route('/')
    def home(): return render_template('home.html')
    @app.route('/about')
    @app.route('/methodology')
    def about(): return render_template('about.html')
    @app.route('/register',methods=['GET','POST'])
    def register():
        if current_user.is_authenticated: return redirect(url_for('dashboard'))
        form=RegisterForm()
        if form.validate_on_submit():
            email=form.email.data.strip().lower()
            if User.query.filter_by(email=email).first(): flash('Email already registered.','error')
            else:
                db.session.add(User(email=email,password=generate_password_hash(form.password.data)))
                try: db.session.commit()
                except IntegrityError: db.session.rollback(); flash('Email already registered.','error')
                else: flash('Account created. Sign in to continue.','success'); return redirect(url_for('login'))
        return render_template('auth.html',form=form,mode='register')
    @app.route('/login',methods=['GET','POST'])
    def login():
        if current_user.is_authenticated: return redirect(url_for('dashboard'))
        form=LoginForm()
        if form.validate_on_submit():
            user=User.query.filter_by(email=form.email.data.strip().lower()).first()
            if user and check_password_hash(user.password,form.password.data): login_user(user); return redirect(url_for('dashboard'))
            flash('Invalid email or password.','error')
        return render_template('auth.html',form=form,mode='login')
    @app.route('/logout',methods=['POST'])
    @login_required
    def logout(): logout_user(); return redirect(url_for('signed_out'))
    @app.route('/signed-out')
    def signed_out():
        if current_user.is_authenticated: return redirect(url_for('dashboard'))
        return render_template('logout.html')
    @app.route('/students')
    @login_required
    def students(): return redirect(url_for('dataset'))
    @app.route('/dashboard')
    @login_required
    def dashboard():
        r=cached(); stats=table('descriptive.csv') if r else None; groups=table('groups.csv') if r else None
        return render_template('dashboard.html',report=r,stats=stats,groups=groups,units=UNITS)
    @app.route('/run-analysis',methods=['POST'])
    @login_required
    def regenerate():
        if not LOCK.acquire(blocking=False): flash('Analysis already running. Try again after it completes.','error'); return redirect(url_for('dashboard'))
        try:
            result=run_analysis(app.config['RAW_PATH'],app.config['OUTPUT_PATH'],app.config['PROCESSED_PATH']); flash(f"Generated results from {result['final_rows']} observations.",'success')
        except (DataError,OSError) as e: flash(str(e),'error')
        finally: LOCK.release()
        return redirect(url_for('dashboard'))
    @app.route('/dataset')
    @login_required
    def dataset():
        r=cached(); q=request.args.get('q','').strip()[:80]; page=max(1,request.args.get('page',1,type=int)); rows=[]; cols=[]; total=0; pages=1
        if r:
            df=table('cleaned.csv'); cols=['date','station_id',*UNITS,'season']; df=df[cols]
            if q: df=df.loc[df.astype(str).apply(lambda s:s.str.contains(q,case=False,regex=False)).any(axis=1)]
            total=len(df); pages=max(1,(total+24)//25); page=min(page,pages); rows=df.iloc[(page-1)*25:page*25].values.tolist()
        return render_template('dataset.html',report=r,rows=rows,cols=cols,page=page,pages=pages,q=q,total=total)
    @app.route('/visualizations')
    @login_required
    def visualizations(): return render_template('visualizations.html',report=cached())
    @app.route('/research/<name>')
    @login_required
    def asset(name):
        if name not in FILES or not cached(): abort(404)
        return send_from_directory(app.config['OUTPUT_PATH'],FILES[name],as_attachment=request.args.get('download')=='1',max_age=0)
    @app.errorhandler(CSRFError)
    def csrf_error(e): return render_template('error.html',message='The form expired or is invalid. Reload the page and try again.'),400
    @app.errorhandler(404)
    def not_found(e): return render_template('404.html'),404
    with app.app_context(): db.create_all()
    return app

app=create_app()
if __name__=='__main__': app.run(host='127.0.0.1',port=5000,debug=False)
