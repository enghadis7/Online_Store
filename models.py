import os

# ----------------- بخش اول: کلاس‌های شیء‌گرا -----------------
class User:
    def __init__(self, username, password, role):
        self.username = username
        self.password = password
        self.role = role

    def __str__(self):
        return f"User: {self.username} ({self.role})"


class Customer(User):
    def __init__(self, username, password, balance=0):
        super().__init__(username, password, role="customer")
        self.balance = float(balance)

    def deposit(self, amount):
        assert amount > 0, "مبلغ شارژ باید بیشتر از صفر باشد!"
        self.balance += amount

    def withdraw(self, amount):
        assert self.balance >= amount, "موجودی کیف پول شما کافی نیست! لطفاً حساب خود را شارژ کنید."
        self.balance -= amount


class Product:
    def __init__(self, product_id, name, price, stock, category):
        self.product_id = product_id
        self.name = name
        self.price = float(price)
        self.stock = int(stock)
        self.category = category

    def reduce_stock(self, quantity):
        assert self.stock >= quantity, "موجودی این کالا در انبار کافی نیست!"
        self.stock -= quantity

    def __str__(self):
        return f"{self.name} - Price: {self.price}"


# ----------------- بخش دوم: مدیریت فایل‌های CSV -----------------

class StoreManager:
    def __init__(self):
        self.products_file = "products.csv"
        self.users_file = "users.csv"
        self.orders_file = "orders.csv"
        self.init_files()

    def init_files(self):
        """ساخت فایل‌ها در صورت عدم وجود"""
        if not os.path.exists(self.products_file):
            with open(self.products_file, 'w', encoding='utf-8') as f:
                f.write("product_id,name,price,stock,category\n")

        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w', encoding='utf-8') as f:
                f.write("username,password,balance,role\n")
                f.write("admin,1234,0,admin\n") # ادمین پیش‌فرض

        if not os.path.exists(self.orders_file):
            with open(self.orders_file, 'w', encoding='utf-8') as f:
                f.write("username,product_id,quantity,total_price\n")

    def load_products(self):
        """خواندن تمام محصولات از فایل"""
        products = {}
        if os.path.exists(self.products_file):
            with open(self.products_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[1:]:
                    if line.strip():
                        p_id, name, price, stock, cat = line.strip().split(',')
                        products[p_id] = Product(p_id, name, price, stock, cat)
        return products

    def save_all_products(self, products):
        """ذخیره مجدد محصولات (مثلاً بعد از کم شدن موجودی انبار)"""
        with open(self.products_file, 'w', encoding='utf-8') as f:
            f.write("product_id,name,price,stock,category\n")
            for p in products.values():
                f.write(f"{p.product_id},{p.name},{p.price},{p.stock},{p.category}\n")

    def load_users(self):
        """خواندن کاربران از فایل دیتابیس"""
        users = {}
        if os.path.exists(self.users_file):
            with open(self.users_file, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                for line in lines[1:]:
                    if line.strip():
                        username, password, balance, role = line.strip().split(',')
                        if role == "admin":
                            users[username] = User(username, password, role)
                        else:
                            users[username] = Customer(username, password, balance)
        return users

    def save_all_users(self, users):
        """به‌روزرسانی فایل کاربران (پس از ثبت‌نام یا تغییر موجودی کیف پول)"""
        with open(self.users_file, 'w', encoding='utf-8') as f:
            f.write("username,password,balance,role\n")
            for u in users.values():
                bal = u.balance if isinstance(u, Customer) else 0
                f.write(f"{u.username},{u.password},{bal},{u.role}\n")

    def log_order(self, username, product_id, quantity, total_price):
        """ثبت فاکتور خرید موفق در فایل اکسل سفارشات"""
        with open(self.orders_file, 'a', encoding='utf-8') as f:
            f.write(f"{username},{product_id},{quantity},{total_price}\n")