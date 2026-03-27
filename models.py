from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from datetime import datetime
import random
import string

db = SQLAlchemy()

# =============================================================================
# USER MODEL - Foydalanuvchilar
# =============================================================================
class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id            = db.Column(db.Integer, primary_key=True)
    full_name     = db.Column(db.String(150), nullable=False)
    username      = db.Column(db.String(150), unique=True, nullable=False, index=True)
    email         = db.Column(db.String(200), unique=True, nullable=True)
    phone         = db.Column(db.String(30), nullable=True)
    password      = db.Column(db.String(255), nullable=False)
    role          = db.Column(db.String(20), default='customer')   # admin | customer
    address       = db.Column(db.String(300), nullable=True)
    avatar_emoji  = db.Column(db.String(10), default='👤')
    bio           = db.Column(db.Text, nullable=True)
    is_active     = db.Column(db.Boolean, default=True)
    total_spent   = db.Column(db.Float, default=0.0)
    bonus_points  = db.Column(db.Integer, default=0)
    joined_at     = db.Column(db.DateTime, default=datetime.utcnow)
    last_login    = db.Column(db.DateTime, nullable=True)

    # Relationships
    orders        = db.relationship('Order',     backref='customer',    lazy='dynamic', cascade='all, delete-orphan')
    reviews       = db.relationship('Review',    backref='author',      lazy='dynamic', cascade='all, delete-orphan')
    favorites     = db.relationship('Favorite',  backref='user',        lazy='dynamic', cascade='all, delete-orphan')
    notifications = db.relationship('Notification', backref='user',     lazy='dynamic', cascade='all, delete-orphan')

    def get_avatar(self):
        avatars = ['🧑', '👩', '🧔', '👨‍💼', '👩‍💼', '🧑‍🍳', '👨‍🎓', '👩‍🎓']
        return self.avatar_emoji or random.choice(avatars)

    def __repr__(self):
        return f'<User {self.username}>'

# =============================================================================
# CATEGORY MODEL - Kategoriyalar
# =============================================================================
class Category(db.Model):
    __tablename__ = 'categories'
    id          = db.Column(db.Integer, primary_key=True)
    name        = db.Column(db.String(100), nullable=False)
    name_uz     = db.Column(db.String(100), nullable=True)
    description = db.Column(db.Text, nullable=True)
    icon        = db.Column(db.String(10),  default='🍽️')
    color       = db.Column(db.String(25),  default='#FF6B35')
    bg_gradient = db.Column(db.String(100), default='linear-gradient(135deg,#FF6B35,#FF2D78)')
    sort_order  = db.Column(db.Integer, default=0)
    is_active   = db.Column(db.Boolean, default=True)
    created_at  = db.Column(db.DateTime, default=datetime.utcnow)

    foods = db.relationship('Food', backref='category', lazy='dynamic')

    def food_count(self):
        return self.foods.filter_by(is_available=True).count()

    def __repr__(self):
        return f'<Category {self.name}>'

# =============================================================================
# FOOD MODEL - Taomlar
# =============================================================================
class Food(db.Model):
    __tablename__ = 'foods'
    id            = db.Column(db.Integer, primary_key=True)
    name          = db.Column(db.String(150), nullable=False)
    name_uz       = db.Column(db.String(150), nullable=True)
    description   = db.Column(db.Text, nullable=True)
    ingredients   = db.Column(db.Text, nullable=True)   # JSON string
    price         = db.Column(db.Float, nullable=False)
    old_price     = db.Column(db.Float, nullable=True)  # Chegirma uchun
    image_emoji   = db.Column(db.String(10), default='🍽️')
    category_id   = db.Column(db.Integer, db.ForeignKey('categories.id'), nullable=True)
    is_popular    = db.Column(db.Boolean, default=False)
    is_new        = db.Column(db.Boolean, default=False)
    is_spicy      = db.Column(db.Boolean, default=False)
    is_vegetarian = db.Column(db.Boolean, default=False)
    is_available  = db.Column(db.Boolean, default=True)
    rating        = db.Column(db.Float, default=4.5)
    review_count  = db.Column(db.Integer, default=0)
    prep_time     = db.Column(db.String(30), default='20-30 min')
    calories      = db.Column(db.Integer, nullable=True)
    weight_grams  = db.Column(db.Integer, nullable=True)
    views_count   = db.Column(db.Integer, default=0)
    order_count   = db.Column(db.Integer, default=0)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    order_items = db.relationship('OrderItem', backref='food', lazy='dynamic')
    reviews     = db.relationship('Review',    backref='food', lazy='dynamic')
    favorites   = db.relationship('Favorite',  backref='food', lazy='dynamic')

    def discount_percent(self):
        if self.old_price and self.old_price > self.price:
            return int((1 - self.price / self.old_price) * 100)
        return 0

    def is_favorited_by(self, user_id):
        return Favorite.query.filter_by(user_id=user_id, food_id=self.id).first() is not None

    def avg_rating(self):
        reviews = self.reviews.all()
        if not reviews:
            return self.rating
        return round(sum(r.rating for r in reviews) / len(reviews), 1)

    def __repr__(self):
        return f'<Food {self.name}>'

# =============================================================================
# ORDER MODEL - Buyurtmalar
# =============================================================================
class Order(db.Model):
    __tablename__ = 'orders'

    STATUS_PENDING   = 'Kutilmoqda'
    STATUS_CONFIRMED = 'Tasdiqlandi'
    STATUS_COOKING   = 'Tayyorlanmoqda'
    STATUS_DELIVERY  = 'Yetkazilmoqda'
    STATUS_DONE      = 'Yetkazildi'
    STATUS_CANCELLED = 'Bekor qilindi'

    ALL_STATUSES = [STATUS_PENDING, STATUS_CONFIRMED, STATUS_COOKING,
                    STATUS_DELIVERY, STATUS_DONE, STATUS_CANCELLED]

    id            = db.Column(db.Integer, primary_key=True)
    order_code    = db.Column(db.String(20), unique=True, nullable=False)
    user_id       = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    total_price   = db.Column(db.Float, nullable=False, default=0)
    delivery_fee  = db.Column(db.Float, default=0)
    discount      = db.Column(db.Float, default=0)
    final_price   = db.Column(db.Float, default=0)
    status        = db.Column(db.String(30), default=STATUS_PENDING)
    payment       = db.Column(db.String(30), default='Naqd')  # Naqd, Karta, Online
    address       = db.Column(db.String(300), nullable=True)
    note          = db.Column(db.Text, nullable=True)
    coupon_code   = db.Column(db.String(30), nullable=True)
    created_at    = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at    = db.Column(db.DateTime, default=datetime.utcnow)
    delivered_at  = db.Column(db.DateTime, nullable=True)

    items = db.relationship('OrderItem', backref='order', lazy='dynamic',
                            cascade='all, delete-orphan')

    def status_icon(self):
        icons = {
            self.STATUS_PENDING:   '⏳',
            self.STATUS_CONFIRMED: '✅',
            self.STATUS_COOKING:   '👨‍🍳',
            self.STATUS_DELIVERY:  '🚴',
            self.STATUS_DONE:      '🎉',
            self.STATUS_CANCELLED: '❌',
        }
        return icons.get(self.status, '📦')

    def status_class(self):
        classes = {
            self.STATUS_PENDING:   'status-pending',
            self.STATUS_CONFIRMED: 'status-done',
            self.STATUS_COOKING:   'status-cooking',
            self.STATUS_DELIVERY:  'status-delivery',
            self.STATUS_DONE:      'status-done',
            self.STATUS_CANCELLED: 'status-cancelled',
        }
        return classes.get(self.status, 'status-pending')

    def __repr__(self):
        return f'<Order #{self.id} {self.status}>'

# =============================================================================
# ORDER ITEM MODEL - Buyurtma tarkibi
# =============================================================================
class OrderItem(db.Model):
    __tablename__ = 'order_items'
    id         = db.Column(db.Integer, primary_key=True)
    order_id   = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=False)
    food_id    = db.Column(db.Integer, db.ForeignKey('foods.id'), nullable=False)
    quantity   = db.Column(db.Integer, default=1)
    unit_price = db.Column(db.Float, nullable=False)
    subtotal   = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f'<OrderItem {self.food_id} x{self.quantity}>'

# =============================================================================
# REVIEW MODEL - Sharhlar
# =============================================================================
class Review(db.Model):
    __tablename__ = 'reviews'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    food_id    = db.Column(db.Integer, db.ForeignKey('foods.id'), nullable=False)
    rating     = db.Column(db.Integer, nullable=False)  # 1-5
    comment    = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def stars(self):
        return '⭐' * self.rating + '☆' * (5 - self.rating)

    def __repr__(self):
        return f'<Review {self.rating}★ by user#{self.user_id}>'

# =============================================================================
# FAVORITE MODEL - Sevimlilar
# =============================================================================
class Favorite(db.Model):
    __tablename__ = 'favorites'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    food_id    = db.Column(db.Integer, db.ForeignKey('foods.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('user_id', 'food_id', name='uq_favorite'),)

# =============================================================================
# COUPON MODEL - Kuponlar
# =============================================================================
class Coupon(db.Model):
    __tablename__ = 'coupons'
    id              = db.Column(db.Integer, primary_key=True)
    code            = db.Column(db.String(30), unique=True, nullable=False)
    discount_type   = db.Column(db.String(20), default='percent')  # percent | fixed
    discount_value  = db.Column(db.Float, nullable=False)
    min_order       = db.Column(db.Float, default=0)
    max_uses        = db.Column(db.Integer, default=100)
    used_count      = db.Column(db.Integer, default=0)
    is_active       = db.Column(db.Boolean, default=True)
    expires_at      = db.Column(db.DateTime, nullable=True)
    created_at      = db.Column(db.DateTime, default=datetime.utcnow)

    def is_valid(self, order_total=0):
        if not self.is_active:
            return False, "Kupon faol emas"
        if self.used_count >= self.max_uses:
            return False, "Kupon limiti tugagan"
        if self.expires_at and datetime.utcnow() > self.expires_at:
            return False, "Kupon muddati o'tgan"
        if order_total < self.min_order:
            return False, f"Minimal buyurtma: {self.min_order:,.0f} so'm"
        return True, "OK"

    def apply(self, order_total):
        if self.discount_type == 'percent':
            return order_total * self.discount_value / 100
        return min(self.discount_value, order_total)

    def __repr__(self):
        return f'<Coupon {self.code}>'

# =============================================================================
# NOTIFICATION MODEL - Bildirishnomalar
# =============================================================================
class Notification(db.Model):
    __tablename__ = 'notifications'
    id         = db.Column(db.Integer, primary_key=True)
    user_id    = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title      = db.Column(db.String(200), nullable=False)
    message    = db.Column(db.Text, nullable=False)
    icon       = db.Column(db.String(10), default='🔔')
    is_read    = db.Column(db.Boolean, default=False)
    link       = db.Column(db.String(200), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def __repr__(self):
        return f'<Notification {self.title}>'

# =============================================================================
# BANNER MODEL - E'lonlar va bannerlar
# =============================================================================
class Banner(db.Model):
    __tablename__ = 'banners'
    id         = db.Column(db.Integer, primary_key=True)
    title      = db.Column(db.String(200), nullable=False)
    subtitle   = db.Column(db.String(300), nullable=True)
    emoji      = db.Column(db.String(10), default='🎉')
    bg_color   = db.Column(db.String(100), default='linear-gradient(135deg,#FF6B35,#FF2D78)')
    link       = db.Column(db.String(200), nullable=True)
    is_active  = db.Column(db.Boolean, default=True)
    sort_order = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    def __repr__(self):
        return f'<Banner {self.title}>'

# =============================================================================
# Helper: Generate unique order code
# =============================================================================
def generate_order_code():
    prefix = 'TB'
    suffix = ''.join(random.choices(string.ascii_uppercase + string.digits, k=6))
    return f'{prefix}-{suffix}'
