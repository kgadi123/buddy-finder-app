from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///buddy_finder.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

# Models
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)

    # Profile fields
    subject = db.Column(db.String(100))
    availability = db.Column(db.String(200))
    location = db.Column(db.String(100))
    bio = db.Column(db.Text)
    profile_complete = db.Column(db.Boolean, default=False)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    sent_requests = db.relationship('BuddyRequest', foreign_keys='BuddyRequest.sender_id', backref='sender', lazy='dynamic')
    received_requests = db.relationship('BuddyRequest', foreign_keys='BuddyRequest.receiver_id', backref='receiver', lazy='dynamic')

class BuddyRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    sender_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    receiver_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    status = db.Column(db.String(20), default='pending')  # pending, accepted, declined
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def homepage():
    return render_template('homepage.html')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')

        # Check if user exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'error')
            return redirect(url_for('signup'))

        if User.query.filter_by(email=email).first():
            flash('Email already registered', 'error')
            return redirect(url_for('signup'))

        # Create new user
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password)
        )
        db.session.add(new_user)
        db.session.commit()

        login_user(new_user)
        flash('Account created successfully!', 'success')
        return redirect(url_for('profile_setup'))

    return render_template('signup.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        user = User.query.filter_by(username=username).first()

        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully!', 'success')

            if not user.profile_complete:
                return redirect(url_for('profile_setup'))
            return redirect(url_for('dashboard'))
        else:
            flash('Invalid username or password', 'error')

    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully', 'success')
    return redirect(url_for('homepage'))

@app.route('/profile_setup', methods=['GET', 'POST'])
@login_required
def profile_setup():
    if request.method == 'POST':
        current_user.subject = request.form.get('subject')
        current_user.availability = request.form.get('availability')
        current_user.location = request.form.get('location')
        current_user.bio = request.form.get('bio')
        current_user.profile_complete = True

        db.session.commit()
        flash('Profile setup complete!', 'success')
        return redirect(url_for('dashboard'))

    return render_template('profile_setup.html')

@app.route('/dashboard')
@login_required
def dashboard():
    if not current_user.profile_complete:
        return redirect(url_for('profile_setup'))

    # Get filter parameters
    subject_filter = request.args.get('subject', '')
    availability_filter = request.args.get('availability', '')

    # Build query
    query = User.query.filter(User.id != current_user.id, User.profile_complete == True)

    if subject_filter:
        query = query.filter(User.subject.contains(subject_filter))
    if availability_filter:
        query = query.filter(User.availability.contains(availability_filter))

    users = query.all()

    # Get list of users current user has sent requests to
    sent_request_ids = [req.receiver_id for req in current_user.sent_requests.filter_by(status='pending').all()]

    # Get accepted buddies
    accepted_buddies = []
    for req in current_user.sent_requests.filter_by(status='accepted').all():
        accepted_buddies.append(req.receiver_id)
    for req in current_user.received_requests.filter_by(status='accepted').all():
        accepted_buddies.append(req.sender_id)

    return render_template('dashboard.html', users=users, sent_request_ids=sent_request_ids, accepted_buddies=accepted_buddies)

@app.route('/send_request/<int:receiver_id>')
@login_required
def send_request(receiver_id):
    # Check if request already exists
    existing = BuddyRequest.query.filter_by(sender_id=current_user.id, receiver_id=receiver_id).first()

    if existing:
        flash('Request already sent!', 'warning')
    else:
        new_request = BuddyRequest(sender_id=current_user.id, receiver_id=receiver_id)
        db.session.add(new_request)
        db.session.commit()
        flash('Buddy request sent!', 'success')

    return redirect(url_for('dashboard'))

@app.route('/requests')
@login_required
def requests():
    # Incoming requests (pending)
    incoming = current_user.received_requests.filter_by(status='pending').all()

    # Sent requests (all statuses)
    sent = current_user.sent_requests.order_by(BuddyRequest.updated_at.desc()).all()

    # Accepted buddies (both sent and received)
    accepted_buddies = []

    # From sent requests
    for req in current_user.sent_requests.filter_by(status='accepted').all():
        accepted_buddies.append({
            'user': req.receiver,
            'since': req.updated_at
        })

    # From received requests
    for req in current_user.received_requests.filter_by(status='accepted').all():
        accepted_buddies.append({
            'user': req.sender,
            'since': req.updated_at
        })

    return render_template('requests.html',
                         incoming_requests=incoming,
                         sent_requests=sent,
                         accepted_buddies=accepted_buddies)

@app.route('/accept_request/<int:request_id>')
@login_required
def accept_request(request_id):
    buddy_request = BuddyRequest.query.get_or_404(request_id)

    if buddy_request.receiver_id != current_user.id:
        flash('Unauthorized action', 'error')
        return redirect(url_for('requests'))

    buddy_request.status = 'accepted'
    buddy_request.updated_at = datetime.utcnow()
    db.session.commit()
    flash(f'You are now buddies with {buddy_request.sender.username}!', 'success')
    return redirect(url_for('requests'))

@app.route('/decline_request/<int:request_id>')
@login_required
def decline_request(request_id):
    buddy_request = BuddyRequest.query.get_or_404(request_id)

    if buddy_request.receiver_id != current_user.id:
        flash('Unauthorized action', 'error')
        return redirect(url_for('requests'))

    buddy_request.status = 'declined'
    buddy_request.updated_at = datetime.utcnow()
    db.session.commit()
    flash('Request declined', 'info')
    return redirect(url_for('requests'))

@app.route('/cancel_request/<int:request_id>')
@login_required
def cancel_request(request_id):
    buddy_request = BuddyRequest.query.get_or_404(request_id)

    if buddy_request.sender_id != current_user.id:
        flash('Unauthorized action', 'error')
        return redirect(url_for('requests'))

    db.session.delete(buddy_request)
    db.session.commit()
    flash('Request cancelled', 'info')
    return redirect(url_for('requests'))

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)
