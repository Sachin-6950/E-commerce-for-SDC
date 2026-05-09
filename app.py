import os
from functools import wraps
import razorpay
from flask import Flask, render_template, session, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-secret-key')
app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('SQLALCHEMY_DATABASE_URI', 'sqlite:///ecommerce.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = os.path.join(app.root_path, 'static', 'uploads')
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # 16 MB max
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Initialize Razorpay Client
razorpay_client = razorpay.Client(
    auth=(os.environ.get('RAZORPAY_KEY_ID', ''), os.environ.get('RAZORPAY_KEY_SECRET', ''))
)

# --- Models ---
class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)

class Product(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Float, nullable=False)
    image = db.Column(db.String(500), nullable=False) # primary image
    category = db.Column(db.String(100), nullable=False)
    rating = db.Column(db.Float, default=0.0)
    reviews_count = db.Column(db.Integer, default=0)
    
    images = db.relationship('ProductImage', backref='product', lazy=True, cascade="all, delete-orphan")
    reviews = db.relationship('Review', backref='product', lazy=True, cascade="all, delete-orphan")

class ProductImage(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    image_url = db.Column(db.String(500), nullable=False)

class Review(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    product_id = db.Column(db.Integer, db.ForeignKey('product.id'), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    rating = db.Column(db.Integer, nullable=False)
    text = db.Column(db.Text, nullable=False)
    user = db.relationship('User', backref='reviews')

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or not current_user.is_admin:
            flash('You do not have permission to access this page.', 'error')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

# --- Routes ---
@app.route('/')
def index():
    page = request.args.get('page', 1, type=int)
    category = request.args.get('category')
    
    query = Product.query
    if category:
        query = query.filter_by(category=category)
        
    # Paginate: 20 items per page
    pagination = query.paginate(page=page, per_page=20, error_out=False)
    products = pagination.items
    
    # Get all unique categories for the sidebar/header
    categories = db.session.query(Product.category).distinct().all()
    categories = [c[0] for c in categories]
    
    return render_template('index.html', products=products, pagination=pagination, categories=categories, current_category=category)

@app.route('/set_location', methods=['POST'])
def set_location():
    location = request.form.get('location')
    if location:
        session['delivery_location'] = location
        flash(f'Delivery location updated to {location}', 'success')
    return redirect(request.referrer or url_for('index'))

@app.route('/product/<int:product_id>')
def product_detail(product_id):
    product = Product.query.get_or_404(product_id)
    return render_template('product.html', product=product)

@app.route('/cart')
def cart():
    # Basic cart implementation using sessions
    cart_items = session.get('cart', {})
    products = []
    total_price = 0
    total_items = 0
    
    for product_id, quantity in cart_items.items():
        product = Product.query.get(product_id)
        if product:
            products.append({
                'product': product,
                'quantity': quantity,
                'subtotal': product.price * quantity
            })
            total_price += product.price * quantity
            total_items += quantity
            
    return render_template('cart.html', cart_items=products, total_price=total_price, total_items=total_items)

@app.route('/add_to_cart/<int:product_id>', methods=['POST'])
def add_to_cart(product_id):
    quantity = int(request.form.get('quantity', 1))
    
    if 'cart' not in session:
        session['cart'] = {}
        
    cart = session['cart']
    product_id_str = str(product_id) # Session keys are strings
    
    if product_id_str in cart:
        cart[product_id_str] += quantity
    else:
        cart[product_id_str] = quantity
        
    session.modified = True
    flash('Item added to cart!', 'success')
    return redirect(url_for('cart'))

@app.route('/remove_from_cart/<int:product_id>', methods=['POST'])
def remove_from_cart(product_id):
    if 'cart' in session:
        cart = session['cart']
        product_id_str = str(product_id)
        if product_id_str in cart:
            del cart[product_id_str]
            session.modified = True
    return redirect(url_for('cart'))

@app.route('/update_cart/<int:product_id>', methods=['POST'])
def update_cart(product_id):
    quantity = int(request.form.get('quantity', 1))
    if 'cart' in session:
        cart = session['cart']
        product_id_str = str(product_id)
        if product_id_str in cart:
            if quantity > 0:
                cart[product_id_str] = quantity
            else:
                del cart[product_id_str]
            session.modified = True
    return redirect(url_for('cart'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.is_admin:
            return redirect(url_for('admin_dashboard'))
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            login_user(user)
            flash('Logged in successfully.', 'success')
            
            if user.is_admin:
                return redirect(url_for('admin_dashboard'))
                
            next_page = request.args.get('next')
            return redirect(next_page or url_for('index'))
        else:
            flash('Invalid email or password.', 'error')
            
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
        
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        user_exists = User.query.filter_by(email=email).first()
        if user_exists:
            flash('Email address already exists', 'error')
            return redirect(url_for('register'))
            
        new_user = User(
            username=username,
            email=email,
            password_hash=generate_password_hash(password, method='scrypt')
        )
        db.session.add(new_user)
        db.session.commit()
        
        login_user(new_user)
        flash('Registration successful! Welcome to Amazin.', 'success')
        return redirect(url_for('index'))
        
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('index'))

@app.route('/checkout', methods=['POST'])
@login_required
def checkout():
    if 'cart' not in session or not session['cart']:
        flash('Your cart is empty', 'error')
        return redirect(url_for('cart'))
        
    # Calculate total in paise (INR * 100)
    total_price = 0
    for product_id_str, quantity in session['cart'].items():
        product = Product.query.get(int(product_id_str))
        if product:
            total_price += product.price * quantity
            
    amount_in_paise = int(total_price * 100)
    
    # Create Razorpay Order
    try:
        order_data = {
            'amount': amount_in_paise,
            'currency': 'INR',
            'receipt': f'receipt_{current_user.id}_{int(os.urandom(4).hex(), 16)}',
            'payment_capture': 1
        }
        razorpay_order = razorpay_client.order.create(data=order_data)
        
        return render_template(
            'payment.html', 
            order_id=razorpay_order['id'],
            amount=amount_in_paise,
            key_id=os.environ.get('RAZORPAY_KEY_ID')
        )
    except Exception as e:
        flash(f'Error creating order: {str(e)}', 'error')
        return redirect(url_for('cart'))

@app.route('/payment/verify', methods=['POST'])
@login_required
def payment_verify():
    # Receive Razorpay payment details
    payment_id = request.form.get('razorpay_payment_id')
    order_id = request.form.get('razorpay_order_id')
    signature = request.form.get('razorpay_signature')
    
    try:
        # Verify the payment signature
        razorpay_client.utility.verify_payment_signature({
            'razorpay_order_id': order_id,
            'razorpay_payment_id': payment_id,
            'razorpay_signature': signature
        })
        
        # Clear the cart upon successful payment
        session['cart'] = {}
        session.modified = True
        
        flash('Payment successful! Your order has been placed.', 'success')
        return redirect(url_for('index'))
    except razorpay.errors.SignatureVerificationError:
        flash('Payment verification failed. Please try again.', 'error')
        return redirect(url_for('cart'))

@app.route('/product/<int:product_id>/review', methods=['POST'])
@login_required
def submit_review(product_id):
    product = Product.query.get_or_404(product_id)
    rating = request.form.get('rating', type=int)
    text = request.form.get('text')
    
    if not rating or rating < 1 or rating > 5:
        flash('Please select a valid rating from 1 to 5.', 'error')
        return redirect(url_for('product_detail', product_id=product.id))
        
    review = Review(product_id=product.id, user_id=current_user.id, rating=rating, text=text)
    db.session.add(review)
    
    # Update product rating
    product.reviews_count += 1
    # Recalculate average
    all_reviews = Review.query.filter_by(product_id=product.id).all()
    # Add the current one which isn't committed yet
    total_rating = sum(r.rating for r in all_reviews) + rating
    product.rating = total_rating / product.reviews_count
    
    db.session.commit()
    flash('Review submitted successfully!', 'success')
    return redirect(url_for('product_detail', product_id=product.id))

@app.route('/page/<string:page_name>')
def static_page(page_name):
    titles = {
        'careers': 'Careers at Dev Sanskriti Store',
        'blog': 'Our Blog',
        'about': 'About Dev Sanskriti Store',
        'sell': 'Sell on Dev Sanskriti Store',
        'affiliate': 'Become an Affiliate',
        'points': 'Shop with Points',
        'help': 'Help Center'
    }
    title = titles.get(page_name, page_name.capitalize().replace('-', ' '))
    return render_template('page.html', title=title)

@app.route('/account')
@login_required
def account():
    return render_template('page.html', title="Your Account")

@app.route('/orders')
@login_required
def orders():
    return render_template('page.html', title="Your Orders")

# --- Admin Routes ---
@app.route('/admin')
@admin_required
def admin_dashboard():
    products = Product.query.order_by(Product.id.desc()).all()
    return render_template('admin_dashboard.html', products=products)

@app.route('/admin/product/new', methods=['GET', 'POST'])
@admin_required
def admin_product_new():
    if request.method == 'POST':
        name = request.form.get('name')
        description = request.form.get('description')
        price = float(request.form.get('price'))
        category = request.form.get('category')
        
        image_url = request.form.get('image_url')
        file = request.files.get('image_file')
        
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image = url_for('static', filename='uploads/' + filename)
        else:
            image = image_url
            
        new_product = Product(name=name, description=description, price=price, image=image, category=category)
        db.session.add(new_product)
        db.session.flush() # flush to get new_product.id
        
        # Handle additional images
        additional_files = request.files.getlist('additional_images')
        for add_file in additional_files:
            if add_file and add_file.filename != '':
                add_filename = secure_filename(add_file.filename)
                add_file.save(os.path.join(app.config['UPLOAD_FOLDER'], add_filename))
                img_url = url_for('static', filename='uploads/' + add_filename)
                db.session.add(ProductImage(product_id=new_product.id, image_url=img_url))
                
        db.session.commit()
        flash('Product created successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    return render_template('admin_product_form.html', product=None)

@app.route('/admin/product/<int:product_id>/edit', methods=['GET', 'POST'])
@admin_required
def admin_product_edit(product_id):
    product = Product.query.get_or_404(product_id)
    if request.method == 'POST':
        product.name = request.form.get('name')
        product.description = request.form.get('description')
        product.price = float(request.form.get('price'))
        product.category = request.form.get('category')
        
        image_url = request.form.get('image_url')
        file = request.files.get('image_file')
        
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            product.image = url_for('static', filename='uploads/' + filename)
        elif image_url:
            product.image = image_url
            
        # Handle additional images
        additional_files = request.files.getlist('additional_images')
        for add_file in additional_files:
            if add_file and add_file.filename != '':
                add_filename = secure_filename(add_file.filename)
                add_file.save(os.path.join(app.config['UPLOAD_FOLDER'], add_filename))
                img_url = url_for('static', filename='uploads/' + add_filename)
                db.session.add(ProductImage(product_id=product.id, image_url=img_url))
        
        db.session.commit()
        flash('Product updated successfully!', 'success')
        return redirect(url_for('admin_dashboard'))
        
    return render_template('admin_product_form.html', product=product)

@app.route('/admin/product/<int:product_id>/delete', methods=['POST'])
@admin_required
def admin_product_delete(product_id):
    product = Product.query.get_or_404(product_id)
    db.session.delete(product)
    db.session.commit()
    flash('Product deleted successfully.', 'success')
    return redirect(url_for('admin_dashboard'))

# --- DB Init Command ---
@app.cli.command("init-db")
def init_db():
    with app.app_context():
        # Drop all tables and recreate them to ensure clean schema (especially for postgres)
        db.drop_all()
        db.create_all()
        print("Database initialized.")
        
        # Seed mock Indian products if empty
        if Product.query.count() == 0:
            from seed import generate_products
            product_data, images_data, reviews_data = generate_products()
            
            # Create a mock user for the mock reviews
            mock_user = User(username="ShantikunjDevotee", email="devotee@example.com", password_hash=generate_password_hash("password123", method="scrypt"))
            db.session.add(mock_user)
            
            # Create Default Admin
            admin_user = User(username="Admin", email="admin@dsvv.ac.in", password_hash=generate_password_hash("admin123", method="scrypt"), is_admin=True)
            db.session.add(admin_user)
            
            db.session.commit()
            
            for p_data in product_data:
                product = Product(**p_data)
                db.session.add(product)
                db.session.flush() # get product.id
                
                for img_url in images_data[p_data['name']]:
                    db.session.add(ProductImage(product_id=product.id, image_url=img_url))
                    
                for r_data in reviews_data[p_data['name']]:
                    db.session.add(Review(product_id=product.id, user_id=mock_user.id, rating=r_data['rating'], text=r_data['text']))
                    
            db.session.commit()
            print(f"Database seeded with {len(product_data)} Shantikunj products with images and reviews.")

if __name__ == '__main__':
    app.run(debug=True, port=5000)
