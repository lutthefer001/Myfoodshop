"""
=============================================================================
TASTY BITES - Oziq-Ovqat Yetkazib Berish Platformasi
Professional Flask Application v4.0
=============================================================================
"""

import os
import sys
import json
import random
from datetime import datetime, timedelta
from functools import wraps

from flask import (Flask, render_template, request, redirect, url_for,
                   flash, jsonify, session, abort, make_response)
from flask_login import (LoginManager, login_user, logout_user,
                         login_required, current_user)
from werkzeug.security import generate_password_hash, check_password_hash

# ─── PATH SETUP ───────────────────────────────────────────────────────────────
basedir = os.path.abspath(os.path.dirname(__file__))
if basedir not in sys.path:
    sys.path.append(basedir)

# ─── APP INITIALIZATION ───────────────────────────────────────────────────────
app = Flask(__name__)
app.config.update(
    SECRET_KEY           = 'tasty-bites-ultra-secret-key-v4-2026',
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'food.db'),
    SQLALCHEMY_TRACK_MODIFICATIONS = False,
    SQLALCHEMY_ENGINE_OPTIONS = {'pool_pre_ping': True},
    SESSION_COOKIE_SAMESITE  = 'Lax',
    PERMANENT_SESSION_LIFETIME = timedelta(days=30),
)

# ─── IMPORT MODELS ────────────────────────────────────────────────────────────
from models import (db, User, Category, Food, Order, OrderItem,
                    Review, Favorite, Coupon, Notification, Banner,
                    generate_order_code)
db.init_app(app)

# ─── LOGIN MANAGER ────────────────────────────────────────────────────────────
login_manager = LoginManager()
login_manager.login_view    = 'login'
login_manager.login_message = "Iltimos, tizimga kiring!"
login_manager.init_app(app)

@login_manager.user_loader
def load_user(uid):
    return User.query.get(int(uid))

# ─── DECORATORS ───────────────────────────────────────────────────────────────
def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return wrapper

# ─── DATABASE SEED DATA ───────────────────────────────────────────────────────
def seed_database():
    with app.app_context():
        db.create_all()

        # ── Admin
        if not User.query.filter_by(username='admin').first():
            db.session.add(User(
                full_name='Tasty Bites Admin', username='admin',
                email='admin@tastybites.uz',
                password=generate_password_hash('admin123'),
                role='admin', avatar_emoji='👨‍🍳'
            ))

        # ── Categories
        if not Category.query.first():
            cats_data = [
                ('Burgerlar',    '🍔', '#FF6B35', 'linear-gradient(135deg,#FF6B35,#FF8C42)', 1),
                ('Pitsa',        '🍕', '#FF2D78', 'linear-gradient(135deg,#FF2D78,#FF6B97)', 2),
                ('Sushi',        '🍣', '#00C9A7', 'linear-gradient(135deg,#00C9A7,#00E5C0)', 3),
                ('Salatlar',     '🥗', '#4CAF50', 'linear-gradient(135deg,#4CAF50,#81C784)', 4),
                ('Ichimliklar',  '🥤', '#2196F3', 'linear-gradient(135deg,#2196F3,#64B5F6)', 5),
                ('Shirinliklar', '🍰', '#9C27B0', 'linear-gradient(135deg,#9C27B0,#CE93D8)', 6),
                ('Lavash',       '🌯', '#FF9800', 'linear-gradient(135deg,#FF9800,#FFB74D)', 7),
                ('Shorva',       '🍲', '#795548', 'linear-gradient(135deg,#795548,#A1887F)', 8),
            ]
            cats = []
            for name, icon, color, grad, order in cats_data:
                c = Category(name=name, icon=icon, color=color,
                             bg_gradient=grad, sort_order=order)
                db.session.add(c)
                cats.append(c)
            db.session.flush()

            # ── Foods
            foods_data = [
                # Burgerlar (cats[0])
                ('Classic Smash Burger', '🍔', 32000, 39000, cats[0], True, False, '15-20 min', 650, 250, 4.9, True,  False,
                 'Mol go\'shtli kotlet, uyda tayyorlangan maxsus sous, tomat va salat bilan'),
                ('Double XL Burger',     '🍔', 48000, None,  cats[0], True, True,  '20-25 min', 890, 380, 4.8, False, False,
                 'Ikki qatlam go\'sht, uch qavat pishloq, karamel piyoz'),
                ('Chicken Crispy',       '🍗', 35000, None,  cats[0], False,False, '20 min',   580, 220, 4.7, False, False,
                 'Qovurilgan tovuq, koleslo va ranch sous bilan'),
                ('Veggie Green Burger',  '🥦', 28000, None,  cats[0], False,False, '15 min',   420, 200, 4.5, False, True,
                 'Sabzavotli kotlet, avokado, tomat va limon sous'),
                # Pitsa (cats[1])
                ('Margarita Classic',    '🍕', 55000, 65000, cats[1], True, False, '25-30 min', 800, 500, 4.9, True,  True,
                 'Klassik italyan pitsa. Mozarella, tomat sous va yangi reyhan'),
                ('BBQ Chicken Pizza',    '🍕', 65000, None,  cats[1], True, False, '25-30 min', 950, 550, 4.8, False, False,
                 'Tovuq, BBQ sous, qizil piyoz va koriander'),
                ('Pepperoni Deluxe',     '🍕', 72000, None,  cats[1], True, True,  '30 min',   1050, 600, 4.9, False, False,
                 'Italyan peperoni, mozzarella, tomat sous'),
                ('4 Cheese Pizza',       '🍕', 78000, None,  cats[1], False,True,  '30 min',   1100, 600, 4.7, False, True,
                 'To\'rt turdagi pishloq: mozarella, parmezan, gorgonzola, gouda'),
                # Sushi (cats[2])
                ('Salmon Maki Set',      '🍣', 85000, 95000, cats[2], True, False, '25 min',   520, 300, 5.0, True,  False,
                 'Norveç salmoni va avokado. 8 ta dona'),
                ('Philadelphia Roll',    '🍱', 95000, None,  cats[2], True, True,  '25 min',   580, 320, 4.9, False, False,
                 'Krem pishloq, salmon, avokado. 8 ta dona'),
                ('Dragon Roll',          '🐉', 105000, None, cats[2], False,True,  '30 min',   620, 350, 4.8, False, False,
                 'Krevetka, avokado va tunasi bilan kaplangan'),
                ('Tuna Sashimi',         '🍣', 120000, None, cats[2], False,False, '20 min',   400, 250, 4.9, False, False,
                 'Yangi tuna, vase va soya sous bilan. 8 ta laxtcha'),
                # Salatlar (cats[3])
                ('Cezar Salat',          '🥗', 38000, None,  cats[3], True, False, '12 min',   350, 280, 4.8, True,  False,
                 'Grillda pishirilgan tovuq, parmezan, crouton va cezar sous'),
                ('Greek Salad',          '🥗', 32000, None,  cats[3], False,False, '10 min',   280, 260, 4.7, False, True,
                 'Feta pishloq, zaytun, pomidor, bodring va dolmabargi'),
                ('Tuna Salad',           '🥗', 42000, None,  cats[3], False,False, '12 min',   320, 270, 4.6, False, False,
                 'Konservdagi tuna, pomidor, salat va limon sous'),
                # Ichimliklar (cats[4])
                ('Coca-Cola 0.5L',       '🥤', 8000,  None,  cats[4], True, False, '2 min',    180, 500, 5.0, False, True,
                 'Muz sovuq Coca-Cola'),
                ('Fresh Orange Juice',   '🍊', 22000, None,  cats[4], True, False, '5 min',    120, 250, 4.9, False, True,
                 'Yangi siqilgan apelsin sharbati'),
                ('Strawberry Milkshake', '🍓', 28000, None,  cats[4], False,True,  '8 min',    380, 350, 4.9, False, False,
                 'Qulupnay va muzqaymoq bilan tayyorlangan'),
                ('Limonada Premium',     '🍋', 20000, None,  cats[4], False,False, '5 min',    95,  300, 4.8, False, True,
                 'Limon, na\'na va shirbet bilan'),
                # Shirinliklar (cats[5])
                ('Shokolad Tort',        '🎂', 45000, 55000, cats[5], True, False, '8 min',    520, 180, 4.9, True,  False,
                 'Belgiya shokoladi va ganash bilan'),
                ('Tiramisu Italiano',    '🍮', 38000, None,  cats[5], True, False, '5 min',    420, 150, 4.9, False, True,
                 'Italyan klassik dessert, mascarpone va espresso'),
                ('Cheesecake NY',        '🍰', 42000, None,  cats[5], False,True,  '5 min',    480, 160, 4.8, False, False,
                 'Krem pishloq va qulupnay sous bilan'),
                # Lavash (cats[6])
                ('Shawarma Classic',     '🌯', 28000, None,  cats[6], True, False, '15 min',   580, 350, 4.8, True,  False,
                 'Tovuq, sabzavotlar, garlic sous va lavash'),
                ('Shawarma Beef',        '🌯', 35000, None,  cats[6], True, False, '15 min',   650, 380, 4.7, False, False,
                 'Mol go\'shti, grilled sabzavotlar va chipotle sous'),
                # Shorva (cats[7])
                ('Lagmon Uy Usulida',    '🍲', 35000, None,  cats[7], True, False, '25 min',   480, 500, 4.9, True,  False,
                 'An\'anaviy o\'zbek lagmoni, mol go\'shti va sabzavotlar'),
                ('Mastava Shorva',       '🥘', 28000, None,  cats[7], False,False, '20 min',   320, 450, 4.7, False, False,
                 'Guruchli o\'zbek mastava shorva'),
            ]

            for (name, emoji, price, old_price, cat, popular, new_, prep,
                 cal, weight, rating, is_popular, veg, desc) in foods_data:
                db.session.add(Food(
                    name=name, description=desc, price=price,
                    old_price=old_price, image_emoji=emoji,
                    category_id=cat.id, is_popular=popular,
                    is_new=new_, is_vegetarian=veg,
                    prep_time=prep, calories=cal,
                    weight_grams=weight, rating=rating,
                    review_count=random.randint(10, 250)
                ))

        # ── Coupons
        if not Coupon.query.first():
            db.session.add_all([
                Coupon(code='YANGI10', discount_type='percent', discount_value=10,
                       min_order=50000, max_uses=500),
                Coupon(code='BEPUL20', discount_type='fixed', discount_value=20000,
                       min_order=100000, max_uses=200),
                Coupon(code='VIP50',   discount_type='percent', discount_value=50,
                       min_order=200000, max_uses=50),
            ])

        # ── Banners
        if not Banner.query.first():
            db.session.add_all([
                Banner(title="Bepul Yetkazib Berish!",
                       subtitle="100,000 so'mdan yuqori buyurtmalarda",
                       emoji="🚀", bg_color="linear-gradient(135deg,#FF6B35,#FF2D78)"),
                Banner(title="Yangi! Sushi Set",
                       subtitle="Salmon va Philadelphia 20% chegirma",
                       emoji="🍣", bg_color="linear-gradient(135deg,#00C9A7,#2196F3)"),
            ])

        db.session.commit()

seed_database()

# ─── JINJA GLOBALS ────────────────────────────────────────────────────────────
@app.context_processor
def inject_globals():
    cart = session.get('cart', {})
    cart_count = sum(cart.values()) if cart else 0
    unread_notifs = 0
    if current_user.is_authenticated:
        unread_notifs = Notification.query.filter_by(
            user_id=current_user.id, is_read=False).count()
    return {
        'site_name':     'TASTY BITES',
        'current_year':  datetime.utcnow().year,
        'cart_count':    cart_count,
        'unread_notifs': unread_notifs,
    }

# ─── ERROR HANDLERS ───────────────────────────────────────────────────────────
@app.errorhandler(404)
def not_found(e):
    return render_template('errors/404.html'), 404

@app.errorhandler(403)
def forbidden(e):
    return render_template('errors/403.html'), 403

@app.errorhandler(500)
def server_error(e):
    return render_template('errors/500.html'), 500

# =============================================================================
#  PUBLIC ROUTES
# =============================================================================

@app.route('/')
def index():
    categories = Category.query.filter_by(is_active=True)\
                               .order_by(Category.sort_order).all()
    popular    = Food.query.filter_by(is_popular=True, is_available=True)\
                           .order_by(Food.order_count.desc()).limit(8).all()
    new_foods  = Food.query.filter_by(is_new=True, is_available=True)\
                           .order_by(Food.created_at.desc()).limit(4).all()
    banners    = Banner.query.filter_by(is_active=True)\
                             .order_by(Banner.sort_order).all()
    return render_template('index.html',
                           categories=categories,
                           popular=popular,
                           new_foods=new_foods,
                           banners=banners)


@app.route('/menu')
def menu():
    cat_id = request.args.get('cat', type=int)
    q      = request.args.get('q', '').strip()
    sort   = request.args.get('sort', 'popular')
    veg    = request.args.get('veg', type=int)  # 1 = vegetarian only

    categories = Category.query.filter_by(is_active=True)\
                               .order_by(Category.sort_order).all()
    query = Food.query.filter_by(is_available=True)

    if cat_id:
        query = query.filter_by(category_id=cat_id)
    if q:
        query = query.filter(
            db.or_(Food.name.ilike(f'%{q}%'),
                   Food.description.ilike(f'%{q}%'))
        )
    if veg:
        query = query.filter_by(is_vegetarian=True)

    if sort == 'price_asc':
        query = query.order_by(Food.price.asc())
    elif sort == 'price_desc':
        query = query.order_by(Food.price.desc())
    elif sort == 'rating':
        query = query.order_by(Food.rating.desc())
    elif sort == 'new':
        query = query.order_by(Food.created_at.desc())
    else:
        query = query.order_by(Food.order_count.desc())

    foods = query.all()
    return render_template('menu.html',
                           foods=foods,
                           categories=categories,
                           active_cat=cat_id,
                           q=q,
                           sort=sort,
                           veg=veg,
                           total=len(foods))


@app.route('/food/<int:food_id>')
def food_detail(food_id):
    food    = Food.query.get_or_404(food_id)
    food.views_count = (food.views_count or 0) + 1
    db.session.commit()
    reviews = Review.query.filter_by(food_id=food_id)\
                          .order_by(Review.created_at.desc()).limit(10).all()
    related = Food.query.filter_by(
        category_id=food.category_id, is_available=True
    ).filter(Food.id != food_id).limit(4).all()
    is_fav  = False
    if current_user.is_authenticated:
        is_fav = Favorite.query.filter_by(
            user_id=current_user.id, food_id=food_id).first() is not None
    return render_template('food_detail.html',
                           food=food,
                           reviews=reviews,
                           related=related,
                           is_fav=is_fav)


@app.route('/search')
def search():
    q     = request.args.get('q', '').strip()
    foods = []
    if q:
        foods = Food.query.filter(
            Food.is_available == True,
            db.or_(Food.name.ilike(f'%{q}%'),
                   Food.description.ilike(f'%{q}%'))
        ).order_by(Food.rating.desc()).all()
    return render_template('search.html', foods=foods, q=q)


# =============================================================================
#  AUTH ROUTES
# =============================================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and check_password_hash(user.password, password):
            if not user.is_active:
                flash("Hisobingiz bloklangan. Admin bilan bog'laning.")
                return redirect(url_for('login'))
            login_user(user, remember=True)
            user.last_login = datetime.utcnow()
            db.session.commit()
            nxt = request.args.get('next')
            return redirect(nxt or url_for('index'))
        flash("Login yoki parol xato!")
    return render_template('login.html')


@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        full_name = request.form.get('full_name', '').strip()
        username  = request.form.get('username', '').strip()
        phone     = request.form.get('phone', '').strip()
        password  = request.form.get('password', '')
        confirm   = request.form.get('confirm', '')

        if len(username) < 3:
            flash("Login kamida 3 harfdan iborat bo'lishi kerak!")
            return redirect(url_for('register'))
        if password != confirm:
            flash("Parollar mos kelmadi!")
            return redirect(url_for('register'))
        if len(password) < 6:
            flash("Parol kamida 6 ta belgidan iborat bo'lishi kerak!")
            return redirect(url_for('register'))
        if User.query.filter_by(username=username).first():
            flash("Bu login band! Boshqa login tanlang.")
            return redirect(url_for('register'))

        user = User(
            full_name=full_name,
            username=username,
            phone=phone,
            password=generate_password_hash(password),
            bonus_points=100,   # Xush kelibsiz bonus!
        )
        db.session.add(user)
        db.session.flush()

        # Welcome notification
        db.session.add(Notification(
            user_id=user.id,
            title="Xush kelibsiz, " + full_name + "!",
            message="Sizga 100 ta bonus ball berildi. Buyurtma berishni boshlang!",
            icon="🎉"
        ))
        db.session.commit()
        login_user(user, remember=True)
        flash("Ro'yxatdan o'tdingiz! Xush kelibsiz 🎉")
        return redirect(url_for('index'))
    return render_template('register.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('cart', None)
    return redirect(url_for('index'))


@app.route('/profile', methods=['GET', 'POST'])
@login_required
def profile():
    if request.method == 'POST':
        current_user.full_name = request.form.get('full_name', current_user.full_name)
        current_user.phone     = request.form.get('phone', current_user.phone)
        current_user.address   = request.form.get('address', current_user.address)
        current_user.bio       = request.form.get('bio', current_user.bio)
        new_pwd = request.form.get('new_password', '').strip()
        if new_pwd:
            if len(new_pwd) < 6:
                flash("Yangi parol kamida 6 ta belgidan iborat bo'lishi kerak!")
                return redirect(url_for('profile'))
            current_user.password = generate_password_hash(new_pwd)
        db.session.commit()
        flash("Profil yangilandi!")
        return redirect(url_for('profile'))

    stats = {
        'orders':   Order.query.filter_by(user_id=current_user.id).count(),
        'spent':    db.session.query(db.func.sum(Order.final_price)).filter_by(
                        user_id=current_user.id,
                        status=Order.STATUS_DONE).scalar() or 0,
        'favs':     Favorite.query.filter_by(user_id=current_user.id).count(),
        'reviews':  Review.query.filter_by(user_id=current_user.id).count(),
    }
    recent_orders = Order.query.filter_by(user_id=current_user.id)\
                               .order_by(Order.created_at.desc()).limit(5).all()
    notifs = Notification.query.filter_by(user_id=current_user.id)\
                               .order_by(Notification.created_at.desc()).limit(10).all()
    return render_template('profile.html',
                           stats=stats,
                           recent_orders=recent_orders,
                           notifs=notifs)


# =============================================================================
#  CART ROUTES
# =============================================================================

def _get_cart():
    return session.get('cart', {})

def _save_cart(cart):
    session['cart'] = cart
    session.modified = True
    return sum(cart.values())


@app.route('/cart/add/<int:food_id>', methods=['POST'])
def cart_add(food_id):
    food = Food.query.get_or_404(food_id)
    if not food.is_available:
        return jsonify({'success': False, 'msg': 'Taom mavjud emas'})
    cart = _get_cart()
    cart[str(food_id)] = cart.get(str(food_id), 0) + 1
    count = _save_cart(cart)
    return jsonify({'success': True, 'count': count,
                    'msg': f'{food.name} savatga qo\'shildi!'})


@app.route('/cart/remove/<int:food_id>', methods=['POST'])
def cart_remove(food_id):
    cart = _get_cart()
    key  = str(food_id)
    if key in cart:
        if cart[key] > 1:
            cart[key] -= 1
        else:
            del cart[key]
    count = _save_cart(cart)
    return jsonify({'success': True, 'count': count})


@app.route('/cart/clear', methods=['POST'])
def cart_clear():
    session['cart'] = {}
    session.modified = True
    return jsonify({'success': True})


@app.route('/cart')
def cart_view():
    raw   = _get_cart()
    items = []
    total = 0
    for fid, qty in raw.items():
        food = Food.query.get(int(fid))
        if food and food.is_available:
            sub   = food.price * qty
            total += sub
            items.append({'food': food, 'qty': qty, 'subtotal': sub})
    delivery_fee = 0 if total >= 100000 else 15000
    return render_template('cart.html',
                           items=items,
                           total=total,
                           delivery_fee=delivery_fee,
                           grand_total=total + delivery_fee)


@app.route('/cart/count')
def cart_count_api():
    cart = _get_cart()
    return jsonify({'count': sum(cart.values())})


# =============================================================================
#  CHECKOUT & ORDERS
# =============================================================================

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    raw = _get_cart()
    if not raw:
        flash("Savat bo'sh! Avval taom qo'shing.")
        return redirect(url_for('menu'))

    # Build cart items
    items = []
    total = 0
    for fid, qty in raw.items():
        food = Food.query.get(int(fid))
        if food and food.is_available:
            sub   = food.price * qty
            total += sub
            items.append({'food': food, 'qty': qty, 'subtotal': sub})

    delivery_fee = 0 if total >= 100000 else 15000

    if request.method == 'POST':
        coupon_code  = request.form.get('coupon', '').strip().upper()
        discount_amt = 0
        coupon_obj   = None

        if coupon_code:
            coupon_obj = Coupon.query.filter_by(code=coupon_code, is_active=True).first()
            if coupon_obj:
                valid, msg = coupon_obj.is_valid(total)
                if valid:
                    discount_amt = coupon_obj.apply(total)
                    flash(f"✅ Kupon qo'llanildi! -{discount_amt:,.0f} so'm chegirma")
                else:
                    flash(f"❌ Kupon xatosi: {msg}")
                    coupon_obj = None

        final = max(0, total + delivery_fee - discount_amt)

        order = Order(
            order_code  = generate_order_code(),
            user_id     = current_user.id,
            total_price = total,
            delivery_fee= delivery_fee,
            discount    = discount_amt,
            final_price = final,
            address     = request.form.get('address', current_user.address or ''),
            note        = request.form.get('note', ''),
            payment     = request.form.get('payment', 'Naqd'),
            coupon_code = coupon_code if coupon_obj else None,
        )
        db.session.add(order)
        db.session.flush()

        for it in items:
            db.session.add(OrderItem(
                order_id   = order.id,
                food_id    = it['food'].id,
                quantity   = it['qty'],
                unit_price = it['food'].price,
                subtotal   = it['subtotal'],
            ))
            # increment order_count on food
            it['food'].order_count = (it['food'].order_count or 0) + it['qty']

        # Update coupon usage
        if coupon_obj:
            coupon_obj.used_count += 1

        # Update user stats
        current_user.total_spent   = (current_user.total_spent or 0) + final
        current_user.bonus_points  = (current_user.bonus_points or 0) + int(final / 1000)

        # Notification to user
        db.session.add(Notification(
            user_id = current_user.id,
            title   = f"Buyurtma #{order.order_code} qabul qilindi!",
            message = f"Jami: {final:,.0f} so'm. Taxminiy yetkazish: 30-50 daqiqa.",
            icon    = "🚀",
            link    = url_for('order_detail', order_id=order.id)
        ))

        db.session.commit()
        session['cart'] = {}
        session.modified = True

        flash(f"🎉 Buyurtmangiz qabul qilindi! Kod: #{order.order_code}")
        return redirect(url_for('order_detail', order_id=order.id))

    return render_template('checkout.html',
                           items=items,
                           total=total,
                           delivery_fee=delivery_fee)


@app.route('/orders')
@login_required
def my_orders():
    page   = request.args.get('page', 1, type=int)
    orders = Order.query.filter_by(user_id=current_user.id)\
                        .order_by(Order.created_at.desc())\
                        .paginate(page=page, per_page=8, error_out=False)
    return render_template('my_orders.html', orders=orders)


@app.route('/order/<int:order_id>')
@login_required
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id and current_user.role != 'admin':
        abort(403)
    items = order.items.all()
    return render_template('order_detail.html', order=order, items=items)


@app.route('/order/<int:order_id>/cancel', methods=['POST'])
@login_required
def cancel_order(order_id):
    order = Order.query.get_or_404(order_id)
    if order.user_id != current_user.id:
        abort(403)
    if order.status not in [Order.STATUS_PENDING, Order.STATUS_CONFIRMED]:
        flash("Bu bosqichda buyurtmani bekor qilib bo'lmaydi!")
        return redirect(url_for('order_detail', order_id=order_id))
    order.status = Order.STATUS_CANCELLED
    db.session.add(Notification(
        user_id=current_user.id,
        title="Buyurtma bekor qilindi",
        message=f"#{order.order_code} buyurtmangiz bekor qilindi.",
        icon="❌"
    ))
    db.session.commit()
    flash("Buyurtma bekor qilindi.")
    return redirect(url_for('my_orders'))


# =============================================================================
#  REVIEW ROUTES
# =============================================================================

@app.route('/food/<int:food_id>/review', methods=['POST'])
@login_required
def add_review(food_id):
    food = Food.query.get_or_404(food_id)
    rating  = int(request.form.get('rating', 5))
    comment = request.form.get('comment', '').strip()
    # Check if user already reviewed
    existing = Review.query.filter_by(user_id=current_user.id, food_id=food_id).first()
    if existing:
        existing.rating  = rating
        existing.comment = comment
        flash("Sharhingiz yangilandi!")
    else:
        db.session.add(Review(
            user_id=current_user.id, food_id=food_id,
            rating=rating, comment=comment
        ))
        food.review_count = (food.review_count or 0) + 1
        flash("Rahmat! Sharhingiz qabul qilindi. ⭐")
    # Update food avg rating
    all_reviews = Review.query.filter_by(food_id=food_id).all()
    if all_reviews:
        food.rating = round(sum(r.rating for r in all_reviews) / len(all_reviews), 1)
    db.session.commit()
    return redirect(url_for('food_detail', food_id=food_id))


# =============================================================================
#  FAVORITES ROUTES
# =============================================================================

@app.route('/favorite/toggle/<int:food_id>', methods=['POST'])
@login_required
def toggle_favorite(food_id):
    Food.query.get_or_404(food_id)
    fav = Favorite.query.filter_by(user_id=current_user.id, food_id=food_id).first()
    if fav:
        db.session.delete(fav)
        db.session.commit()
        return jsonify({'success': True, 'is_fav': False, 'msg': "Sevimlilardan olib tashlandi"})
    else:
        db.session.add(Favorite(user_id=current_user.id, food_id=food_id))
        db.session.commit()
        return jsonify({'success': True, 'is_fav': True, 'msg': "Sevimlilar ga qo'shildi ❤️"})


@app.route('/favorites')
@login_required
def favorites():
    favs  = Favorite.query.filter_by(user_id=current_user.id)\
                           .order_by(Favorite.created_at.desc()).all()
    foods = [f.food for f in favs]
    return render_template('favorites.html', foods=foods)


# =============================================================================
#  NOTIFICATIONS
# =============================================================================

@app.route('/notifications')
@login_required
def notifications():
    notifs = Notification.query.filter_by(user_id=current_user.id)\
                               .order_by(Notification.created_at.desc()).all()
    # Mark all as read
    for n in notifs:
        n.is_read = True
    db.session.commit()
    return render_template('notifications.html', notifs=notifs)


# =============================================================================
#  COUPON CHECK API
# =============================================================================

@app.route('/api/coupon/check', methods=['POST'])
@login_required
def api_check_coupon():
    code  = request.json.get('code', '').strip().upper()
    total = request.json.get('total', 0)
    coupon = Coupon.query.filter_by(code=code, is_active=True).first()
    if not coupon:
        return jsonify({'valid': False, 'msg': "Kupon topilmadi"})
    valid, msg = coupon.is_valid(total)
    if not valid:
        return jsonify({'valid': False, 'msg': msg})
    discount = coupon.apply(total)
    return jsonify({'valid': True, 'discount': discount,
                    'msg': f"Chegirma: -{discount:,.0f} so'm"})


# =============================================================================
#  ADMIN ROUTES
# =============================================================================

@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    stats = {
        'orders':       Order.query.count(),
        'foods':        Food.query.count(),
        'users':        User.query.filter_by(role='customer').count(),
        'revenue':      db.session.query(db.func.sum(Order.final_price))\
                                  .filter_by(status=Order.STATUS_DONE).scalar() or 0,
        'pending':      Order.query.filter_by(status=Order.STATUS_PENDING).count(),
        'today_orders': Order.query.filter(
                            Order.created_at >= datetime.utcnow().replace(
                                hour=0, minute=0, second=0)
                        ).count(),
    }
    recent_orders = Order.query.order_by(Order.created_at.desc()).limit(10).all()
    top_foods     = Food.query.order_by(Food.order_count.desc()).limit(5).all()
    return render_template('admin/dashboard.html',
                           stats=stats,
                           orders=recent_orders,
                           top_foods=top_foods)


@app.route('/admin/orders')
@login_required
@admin_required
def admin_orders():
    status = request.args.get('status', '')
    query  = Order.query.order_by(Order.created_at.desc())
    if status:
        query = query.filter_by(status=status)
    page   = request.args.get('page', 1, type=int)
    orders = query.paginate(page=page, per_page=15, error_out=False)
    return render_template('admin/orders.html',
                           orders=orders,
                           statuses=Order.ALL_STATUSES,
                           active_status=status)


@app.route('/admin/order/<int:oid>/status', methods=['POST'])
@login_required
@admin_required
def admin_update_status(oid):
    order  = Order.query.get_or_404(oid)
    status = request.form.get('status')
    if status in Order.ALL_STATUSES:
        order.status     = status
        order.updated_at = datetime.utcnow()
        if status == Order.STATUS_DONE:
            order.delivered_at = datetime.utcnow()
        db.session.add(Notification(
            user_id = order.user_id,
            title   = f"Buyurtma holati o'zgardi: {status}",
            message = f"#{order.order_code} buyurtmangiz: {order.status_icon()} {status}",
            icon    = order.status_icon(),
            link    = url_for('order_detail', order_id=order.id)
        ))
        db.session.commit()
        flash(f"Holat yangilandi: {status}")
    return redirect(url_for('admin_orders'))


@app.route('/admin/foods')
@login_required
@admin_required
def admin_foods():
    foods      = Food.query.order_by(Food.created_at.desc()).all()
    categories = Category.query.filter_by(is_active=True).all()
    return render_template('admin/foods.html', foods=foods, categories=categories)


@app.route('/admin/food/add', methods=['POST'])
@login_required
@admin_required
def admin_add_food():
    try:
        food = Food(
            name        = request.form.get('name', '').strip(),
            description = request.form.get('description', '').strip(),
            price       = float(request.form.get('price', 0)),
            old_price   = float(p) if (p := request.form.get('old_price', '').strip()) else None,
            image_emoji = request.form.get('emoji', '🍽️').strip() or '🍽️',
            category_id = int(request.form.get('category_id', 1)),
            prep_time   = request.form.get('prep_time', '20 min').strip(),
            calories    = int(c) if (c := request.form.get('calories', '').strip()) else None,
            weight_grams= int(w) if (w := request.form.get('weight', '').strip()) else None,
            is_popular  = 'is_popular'   in request.form,
            is_new      = 'is_new'       in request.form,
            is_spicy    = 'is_spicy'     in request.form,
            is_vegetarian='is_vegetarian' in request.form,
        )
        db.session.add(food)
        db.session.commit()
        flash(f"'{food.name}' qo'shildi!")
    except Exception as exc:
        flash(f"Xato: {exc}")
    return redirect(url_for('admin_foods'))


@app.route('/admin/food/edit/<int:fid>', methods=['GET', 'POST'])
@login_required
@admin_required
def admin_edit_food(fid):
    food       = Food.query.get_or_404(fid)
    categories = Category.query.filter_by(is_active=True).all()
    if request.method == 'POST':
        food.name         = request.form.get('name', food.name).strip()
        food.description  = request.form.get('description', food.description).strip()
        food.price        = float(request.form.get('price', food.price))
        food.image_emoji  = request.form.get('emoji', food.image_emoji).strip() or food.image_emoji
        food.category_id  = int(request.form.get('category_id', food.category_id))
        food.prep_time    = request.form.get('prep_time', food.prep_time).strip()
        food.is_popular   = 'is_popular' in request.form
        food.is_new       = 'is_new'     in request.form
        food.is_available = 'is_available' in request.form
        food.is_spicy     = 'is_spicy'   in request.form
        food.is_vegetarian= 'is_vegetarian' in request.form
        food.updated_at   = datetime.utcnow()
        db.session.commit()
        flash(f"'{food.name}' yangilandi!")
        return redirect(url_for('admin_foods'))
    return render_template('admin/food_edit.html', food=food, categories=categories)


@app.route('/admin/food/delete/<int:fid>', methods=['POST'])
@login_required
@admin_required
def admin_delete_food(fid):
    food = Food.query.get_or_404(fid)
    name = food.name
    db.session.delete(food)
    db.session.commit()
    flash(f"'{name}' o'chirildi!")
    return redirect(url_for('admin_foods'))


@app.route('/admin/users')
@login_required
@admin_required
def admin_users():
    users = User.query.order_by(User.joined_at.desc()).all()
    return render_template('admin/users.html', users=users)


@app.route('/admin/user/<int:uid>/toggle', methods=['POST'])
@login_required
@admin_required
def admin_toggle_user(uid):
    user = User.query.get_or_404(uid)
    if user.role == 'admin':
        flash("Admin hisobini o'zgartirish mumkin emas!")
        return redirect(url_for('admin_users'))
    user.is_active = not user.is_active
    db.session.commit()
    status = "faollashtirildi" if user.is_active else "bloklandi"
    flash(f"Foydalanuvchi {status}.")
    return redirect(url_for('admin_users'))


@app.route('/admin/categories')
@login_required
@admin_required
def admin_categories():
    cats = Category.query.order_by(Category.sort_order).all()
    return render_template('admin/categories.html', cats=cats)


@app.route('/admin/category/add', methods=['POST'])
@login_required
@admin_required
def admin_add_category():
    cat = Category(
        name       = request.form.get('name', '').strip(),
        icon       = request.form.get('icon', '🍽️').strip(),
        color      = request.form.get('color', '#FF6B35').strip(),
        sort_order = int(request.form.get('sort_order', 99)),
    )
    db.session.add(cat)
    db.session.commit()
    flash(f"'{cat.name}' kategoriyasi qo'shildi!")
    return redirect(url_for('admin_categories'))


@app.route('/admin/coupons')
@login_required
@admin_required
def admin_coupons():
    coupons = Coupon.query.order_by(Coupon.created_at.desc()).all()
    return render_template('admin/coupons.html', coupons=coupons)


@app.route('/admin/coupon/add', methods=['POST'])
@login_required
@admin_required
def admin_add_coupon():
    coupon = Coupon(
        code           = request.form.get('code', '').strip().upper(),
        discount_type  = request.form.get('discount_type', 'percent'),
        discount_value = float(request.form.get('discount_value', 10)),
        min_order      = float(request.form.get('min_order', 0)),
        max_uses       = int(request.form.get('max_uses', 100)),
    )
    try:
        db.session.add(coupon)
        db.session.commit()
        flash(f"Kupon '{coupon.code}' yaratildi!")
    except Exception as e:
        flash(f"Xato: {e}")
    return redirect(url_for('admin_coupons'))


@app.route('/admin/coupon/toggle/<int:cid>', methods=['POST'])
@login_required
@admin_required
def admin_toggle_coupon(cid):
    coupon = Coupon.query.get_or_404(cid)
    coupon.is_active = not coupon.is_active
    db.session.commit()
    flash("Kupon holati yangilandi!")
    return redirect(url_for('admin_coupons'))


# ─── JSON API ─────────────────────────────────────────────────────────────────

@app.route('/api/status')
def api_status():
    return jsonify({
        'status':  'online',
        'version': '4.0.0',
        'time':    datetime.utcnow().isoformat(),
    })


@app.route('/api/foods')
def api_foods():
    foods = Food.query.filter_by(is_available=True)\
                      .order_by(Food.rating.desc()).all()
    return jsonify([{
        'id':          f.id,
        'name':        f.name,
        'price':       f.price,
        'emoji':       f.image_emoji,
        'rating':      f.rating,
        'category':    f.category.name if f.category else None,
        'is_popular':  f.is_popular,
        'prep_time':   f.prep_time,
    } for f in foods])


@app.route('/api/order/<int:oid>/status')
@login_required
def api_order_status(oid):
    order = Order.query.get_or_404(oid)
    if order.user_id != current_user.id and current_user.role != 'admin':
        abort(403)
    return jsonify({
        'order_id': order.id,
        'code':     order.order_code,
        'status':   order.status,
        'icon':     order.status_icon(),
    })


# ─── RUN ──────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
