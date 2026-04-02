import os
import uuid
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from models import db, User, Movie, Theatre, Show, Booking

app = Flask(__name__)
app.secret_key = 'super_secret_key_for_this_movie_app'

# Database configuration
BASE_DIR = os.path.abspath(os.path.dirname(__name__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(BASE_DIR, 'booking.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

# ==== AUTHENTICATION HELPERS ====
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "danger")
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or not session.get('is_admin'):
            flash("You must be an admin to access this page.", "danger")
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# ==== ROUTES ====
@app.route('/')
def index():
    movies = Movie.query.all()
    user = User.query.get(session['user_id']) if 'user_id' in session else None
    return render_template('index.html', movies=movies, user=user)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password_hash, password):
            session['user_id'] = user.id
            session['username'] = user.username
            session['is_admin'] = user.is_admin
            flash('Login successful!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password', 'danger')
            
    return render_template('auth.html', mode='login')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        if User.query.filter_by(username=username).first():
            flash('Username already exists', 'danger')
        else:
            hashed_password = generate_password_hash(password)
            new_user = User(username=username, password_hash=hashed_password, is_admin=False)
            db.session.add(new_user)
            db.session.commit()
            flash('Registration successful. Please log in.', 'success')
            return redirect(url_for('login'))
            
    return render_template('auth.html', mode='register')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/movie/<int:movie_id>')
def movie_details(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    shows = Show.query.filter_by(movie_id=movie.id).all()
    user = User.query.get(session['user_id']) if 'user_id' in session else None
    return render_template('movie_details.html', movie=movie, shows=shows, user=user)

@app.route('/show/<int:show_id>')
@login_required
def seat_selection(show_id):
    show = Show.query.get_or_404(show_id)
    bookings = Booking.query.filter_by(show_id=show.id).all()
    booked_seats = []
    for booking in bookings:
        booked_seats.extend(booking.seats.split(','))
        
    user = User.query.get(session['user_id'])
    return render_template('seat_selection.html', show=show, booked_seats=booked_seats, user=user)

@app.route('/book', methods=['POST'])
@login_required
def book_tickets():
    data = request.json
    show_id = data.get('show_id')
    seats = data.get('seats') # list of seats e.g. ["A1", "A2"]
    
    if not seats or not show_id:
        return jsonify({'success': False, 'message': 'Invalid data'})
        
    show = Show.query.get(show_id)
    if not show:
        return jsonify({'success': False, 'message': 'Show not found'})
        
    # Check if seats are already booked
    existing_bookings = Booking.query.filter_by(show_id=show.id).all()
    booked_seats = []
    for b in existing_bookings:
        booked_seats.extend(b.seats.split(','))
        
    for seat in seats:
        if seat in booked_seats:
            return jsonify({'success': False, 'message': f'Seat {seat} is already booked!'})
            
    total_price = len(seats) * show.price
    booking_id = str(uuid.uuid4())
    
    new_booking = Booking(
        id=booking_id,
        user_id=session['user_id'],
        show_id=show.id,
        seats=','.join(seats),
        total_price=total_price
    )
    db.session.add(new_booking)
    db.session.commit()
    
    return jsonify({'success': True, 'booking_id': booking_id})

@app.route('/ticket/<booking_id>')
@login_required
def ticket_confirmation(booking_id):
    booking = Booking.query.get_or_404(booking_id)
    
    # Ensure they are allowed to see it
    if booking.user_id != session['user_id'] and not session.get('is_admin'):
        flash('Unauthorized access', 'danger')
        return redirect(url_for('index'))
        
    user = User.query.get(session['user_id'])
    return render_template('ticket_confirmation.html', booking=booking, user=user)


# ==== ADMIN ROUTES ====
@app.route('/admin')
@admin_required
def admin_dashboard():
    movies = Movie.query.all()
    theatres = Theatre.query.all()
    shows = Show.query.all()
    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()
    user = User.query.get(session['user_id'])
    return render_template('admin_dashboard.html', movies=movies, theatres=theatres, shows=shows, bookings=bookings, user=user)

@app.route('/admin/movie/add', methods=['POST'])
@admin_required
def add_movie():
    title = request.form['title']
    description = request.form['description']
    duration = request.form['duration']
    image_url = request.form['image_url']
    
    new_movie = Movie(title=title, description=description, duration=int(duration), image_url=image_url)
    db.session.add(new_movie)
    db.session.commit()
    flash('Movie added successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/movie/delete/<int:movie_id>', methods=['POST'])
@admin_required
def delete_movie(movie_id):
    movie = Movie.query.get_or_404(movie_id)
    db.session.delete(movie)
    db.session.commit()
    flash('Movie deleted successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/show/add', methods=['POST'])
@admin_required
def add_show():
    movie_id = request.form['movie_id']
    theatre_id = request.form['theatre_id']
    start_time = request.form['start_time']
    price = request.form['price']
    
    new_show = Show(movie_id=int(movie_id), theatre_id=int(theatre_id), start_time=start_time, price=float(price))
    db.session.add(new_show)
    db.session.commit()
    flash('Show added successfully', 'success')
    return redirect(url_for('admin_dashboard'))

@app.context_processor
def inject_now():
    from datetime import datetime
    return {'now': datetime.utcnow()}

if __name__ == '__main__':
    app.run(debug=True, port=5000)
