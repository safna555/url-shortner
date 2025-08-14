from flask import Flask, request, redirect, render_template, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import string, random

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///urls.db'
app.config['SECRET_KEY'] = 'change_this_secret'
db = SQLAlchemy(app)

# Database model
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    long_url = db.Column(db.String(500), nullable=False)
    short_code = db.Column(db.String(10), unique=True, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Generate short code
def generate_code(length=6):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        long_url = request.form['long_url'].strip()
        if not long_url.startswith(('http://', 'https://')):
            flash('URL must start with http:// or https://', 'danger')
            return redirect(url_for('index'))

        code = generate_code()
        new_url = URL(long_url=long_url, short_code=code)
        db.session.add(new_url)
        db.session.commit()
        flash(f"Short URL: {request.url_root}{code}", 'success')

    urls = URL.query.order_by(URL.created_at.desc()).limit(10).all()
    return render_template('index.html', urls=urls)

@app.route('/<short_code>')
def redirect_url(short_code):
    url = URL.query.filter_by(short_code=short_code).first()
    if url:
        return redirect(url.long_url)
    return render_template('not_found.html', code=short_code), 404

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
