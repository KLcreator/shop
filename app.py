from models import  db, Product
from flask import Flask, render_template, request, redirect, url_for, flash, session
import os

app = Flask(__name__)


#НАСТРОЙКА БД
#Если у вас другая бд то меняем shop.db на другое название
app.config['SECRET_KEY'] = 'your-secret-key-here'  # Замени в продакшене!
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(app.instance_path, 'shop.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


# Создаём папку instance, если её нет. Это папка для DB
os.makedirs(app.instance_path, exist_ok=True)
db.init_app(app)


# Флаг для инициализации БД один раз
_initialized = False





# Инициализация корзины в сессии
@app.before_request
def init_app():
    global _initialized
    # Инициализация корзины
    if 'cart' not in session:
        session['cart'] = []

    # Инициализация БД один раз
    if not _initialized:
        with app.app_context():
            db.create_all()
            if Product.query.count() == 0:
                demo_products = [
                    Product(name="Футболка", description="Хлопковая футболка", price=990.0),
                    Product(name="Кружка", description="Керамическая кружка", price=490.0),
                    Product(name="Блокнот", description="Твёрдый переплёт, 80 листов", price=290.0),
                ]
                for p in demo_products:
                    db.session.add(p)
                db.session.commit()
        _initialized = True






# Настройки администратора (в продакшене — вынесите в .env!)
ADMIN_USERNAME = 'admin'
ADMIN_PASSWORD = 'password'  # ← замените на свой!


@app.route('/admin/add', methods=['GET', 'POST'])
def admin_add():
    if not session.get('admin_logged_in'):
        flash('Пожалуйста, войдите как администратор.', 'error')
        return redirect(url_for('admin_login'))
    # Если дошли сюда — пользователь авторизован
    if request.method == "POST":
        name = request.form['name'] #ПОЛУЧАЕМ ИЗ ИНПУТА
        description = request.form['description'] #ПОЛУЧАЕМ ИЗ ИНПУТА
        price = float(request.form['price'])#ПОЛУЧАЕМ ИЗ ИНПУТА
        image_url = request.form['image_url']
        #Создаём продукт на основе инпутов
        product = Product(name = name, description = description, price = price, image_url = image_url)
        db.session.add(product) #добавляем в бд
        db.session.commit() #обновляем бд
        flash(f'Товар "{name}" успешно добавлен!', 'success') #сообщаем
        return redirect(url_for('index')) #переходим на главную страницу
    return render_template('add.html')


@app.route('/admin/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Здесь можно добавить логику регистрации (например, сохранение в БД)
        username = request.form['username']
        password = request.form['password']
        # Пример: flash("Регистрация пока не реализована — только демо.", "info")
        flash('Регистрация недоступна. Используй вход как админ.', 'info')
        return redirect(url_for('register'))
    return render_template('reg.html')


@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            flash('Вы вошли как администратор!', 'success')
            return redirect(url_for('admin_add'))
        else:
            flash('Неверный логин или пароль!', 'error')
    return render_template('login.html')


@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_logged_in', None)
    flash('Вы вышли из админки.', 'info')
    return redirect(url_for('index'))



# Главная страница — каталог товаров
@app.route('/')
def index():
    products = Product.query.all() #ВОТ ЭТОО! Можем получить все продукты из БД
    return render_template('index.html', products=products)



@app.route('/add_to_cart/<int:product_id>')
def add_to_cart(product_id):
    # ищем продукт по id, иначе выдадим ошибку 404
    product = Product.query.get_or_404(product_id)
    cart = session['cart'] #для удобства даем переменную cart вместо session['cart']
    cart.append(product_id) #добавляем продукт
    session['cart'] = cart #обновляем корзину
    flash(f'"{product.name}" добавлен в корзину!', 'success')
    return redirect(url_for('index')) #переходим на главную страницу

@app.route('/cart')
def cart():
    cart_ids = session.get('cart', []) #получаем корзину
    if cart_ids:
        products = Product.query.filter(Product.id.in_(cart_ids)).all()
        total = sum(p.price  for p in products) #суммируем по прайсу все продукты в корзине
    else:
        products = []
        total = 0

    return render_template('cart.html', products=products, total=total)









if __name__ == '__main__':
    app.run(debug=True)



