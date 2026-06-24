import tkinter as tk
from tkinter import messagebox, ttk
from models import StoreManager, Customer

class StoreApp:
    def __init__(self, root):
        self.root = root
        self.root.title("سامانه مدیریت فروشگاه آنلاین")
        self.root.geometry("450x400")
        
        self.manager = StoreManager()
        self.current_user = None # کاربری که هم‌اکنون وارد شده است
        
        self.show_login_page()

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    # ----------------- ۱. صفحه ورود -----------------
    def show_login_page(self):
        self.clear_window()
        self.root.geometry("400x400")

        tk.Label(self.root, text="خوش آمدید", font=("Arial", 16, "bold")).pack(pady=20)

        tk.Label(self.root, text="نام کاربری:").pack()
        self.username_entry = tk.Entry(self.root, font=("Arial", 12))
        self.username_entry.pack(pady=5)

        tk.Label(self.root, text="رمز عبور:").pack()
        self.password_entry = tk.Entry(self.root, show="*", font=("Arial", 12))
        self.password_entry.pack(pady=5)

        tk.Button(self.root, text="ورود به حساب", bg="#2ecc71", fg="white", width=15, command=self.login_action).pack(pady=10)
        tk.Button(self.root, text="ثبت‌نام کاربر جدید", bg="#3498db", fg="white", width=15, command=self.show_signup_page).pack()

    def login_action(self):
        username = self.username_entry.get()
        password = self.password_entry.get()

        users = self.manager.load_users()

        if username in users and users[username].password == password:
            self.current_user = users[username]
            if self.current_user.role == "admin":
                messagebox.showinfo("موفقیت", "خوش آمدید مدیر!")
                self.show_admin_dashboard()
            else:
                messagebox.showinfo("موفقیت", f"خوش آمدید {username}!")
                self.show_customer_dashboard()
        else:
            messagebox.showerror("خطا", "نام کاربری یا رمز عبور اشتباه است.")

    # ----------------- ۲. صفحه ثبت‌نام مشتری جدید -----------------
    def show_signup_page(self):
        self.clear_window()
        
        tk.Label(self.root, text="ثبت‌نام حساب جدید", font=("Arial", 14, "bold"), fg="#3498db").pack(pady=20)

        tk.Label(self.root, text="نام کاربری دلخواه:").pack()
        self.su_username = tk.Entry(self.root, font=("Arial", 12))
        self.su_username.pack(pady=5)

        tk.Label(self.root, text="رمز عبور:").pack()
        self.su_password = tk.Entry(self.root, show="*", font=("Arial", 12))
        self.su_password.pack(pady=5)

        tk.Button(self.root, text="ایجاد حساب", bg="#3498db", fg="white", command=self.signup_action).pack(pady=15)
        tk.Button(self.root, text="بازگشت به ورود", bg="gray", fg="white", command=self.show_login_page).pack()

    def signup_action(self):
        username = self.su_username.get()
        password = self.su_password.get()

        if not username or not password:
            messagebox.showwarning("اخطار", "لطفاً تمامی فیلدها را پر کنید.")
            return

        users = self.manager.load_users()
        if username in users:
            messagebox.showerror("خطا", "این نام کاربری از قبل وجود دارد!")
            return

        # ساخت مشتری جدید و ذخیره در فایل
        users[username] = Customer(username, password, balance=0)
        self.manager.save_all_users(users)
        
        messagebox.showinfo("موفقیت", "حساب شما با موفقیت ساخته شد. اکنون می‌توانید وارد شوید.")
        self.show_login_page()

    # ----------------- ۳. پنل مدیریت (ادمین) -----------------
    def show_admin_dashboard(self):
        self.clear_window()
        self.root.geometry("450x450")

        tk.Label(self.root, text="پنل مدیریت انبار کالا", font=("Arial", 14, "bold")).pack(pady=10)
        
        frame = tk.LabelFrame(self.root, text="مشخصات کالا")
        frame.pack(pady=10, padx=20, fill="x")

        fields = [("شناسه کالا:", "id"), ("نام کالا:", "name"), ("قیمت:", "price"), ("موجودی:", "stock"), ("دسته‌بندی:", "cat")]
        self.entries = {}
        
        for idx, (label_text, key) in enumerate(fields):
            tk.Label(frame, text=label_text).grid(row=idx, column=0, padx=5, pady=3)
            entry = tk.Entry(frame)
            entry.grid(row=idx, column=1, padx=5, pady=3)
            self.entries[key] = entry

        tk.Button(frame, text="اضافه کردن به انبار", bg="#2ecc71", fg="white", command=self.admin_add_product).grid(row=5, columnspan=2, pady=10)
        tk.Button(self.root, text="خروج از حساب", bg="red", fg="white", command=self.show_login_page).pack(pady=10)

    def admin_add_product(self):
        p_id = self.entries["id"].get()
        name = self.entries["name"].get()
        price = self.entries["price"].get()
        stock = self.entries["stock"].get()
        cat = self.entries["cat"].get()

        if not (p_id and name and price and stock and cat):
            messagebox.showwarning("اخطار", "همه فیلدها باید پر شوند.")
            return

        products = self.manager.load_products()
        from models import Product
        products[p_id] = Product(p_id, name, price, stock, cat)
        self.manager.save_all_products(products)

        messagebox.showinfo("موفقیت", "کالا با موفقیت ثبت شد.")
        for entry in self.entries.values():
            entry.delete(0, tk.END)

    # ----------------- ۴. پنل مشتری (خرید و کیف پول) -----------------
    def show_customer_dashboard(self):
        self.clear_window()
        self.root.geometry("600x500")

        # نمایش میزان دارایی کیف پول
        self.wallet_label = tk.Label(self.root, text=f"موجودی کیف پول شما: {self.current_user.balance} تومان", font=("Arial", 12, "bold"), fg="blue")
        self.wallet_label.pack(pady=10)

        # بخش شارژ کیف پول
        wallet_frame = tk.Frame(self.root)
        wallet_frame.pack(pady=5)
        self.charge_entry = tk.Entry(wallet_frame, width=15)
        self.charge_entry.pack(side="left", padx=5)
        tk.Button(wallet_frame, text="شارژ کیف پول", bg="#9b59b6", fg="white", command=self.charge_wallet_action).pack(side="left")

        tk.Label(self.root, text="لیست کالاهای فروشگاه (برای خرید کالا را انتخاب کنید):", font=("Arial", 10)).pack(pady=10)

        # جدول نمایش محصولات 
        self.tree = ttk.Treeview(self.root, columns=("id", "name", "price", "stock", "cat"), show="headings", height=8)
        self.tree.heading("id", text="شناسه")
        self.tree.heading("name", text="نام کالا")
        self.tree.heading("price", text="قیمت (تومان)")
        self.tree.heading("stock", text="موجودی انبار")
        self.tree.heading("cat", text="دسته‌بندی")
        
        self.tree.column("id", width=60, anchor="center")
        self.tree.column("name", width=120, anchor="center")
        self.tree.column("price", width=100, anchor="center")
        self.tree.column("stock", width=80, anchor="center")
        self.tree.column("cat", width=100, anchor="center")
        self.tree.pack(padx=20, fill="x")

        self.refresh_product_table()

        # بخش تعیین تعداد و دکمه خرید
        buy_frame = tk.Frame(self.root)
        buy_frame.pack(pady=15)
        tk.Label(buy_frame, text="تعداد درخواستی:").pack(side="left", padx=5)
        self.qty_entry = tk.Entry(buy_frame, width=5)
        self.qty_entry.insert(0, "1")
        self.qty_entry.pack(side="left", padx=5)
        tk.Button(buy_frame, text="🛍️ خرید نهایی کالا", bg="#e74c3c", fg="white", font=("Arial", 11, "bold"), command=self.buy_product_action).pack(side="left", padx=10)

        tk.Button(self.root, text="خروج از حساب", bg="gray", fg="white", command=self.show_login_page).pack(pady=10)

    def refresh_product_table(self):
        """بروزرسانی داده‌های داخل جدول گرافیکی کالاها"""
        for item in self.tree.get_children():
            self.tree.delete(item)
        products = self.manager.load_products()
        for p in products.values():
            self.tree.insert("", "end", values=(p.product_id, p.name, p.price, p.stock, p.category))

    def charge_wallet_action(self):
        try:
            amount = float(self.charge_entry.get())
            # اجرای متد شارژ مجهز به assert
            self.current_user.deposit(amount)
            
            # ذخیره دارایی جدید در فایل کاربران
            users = self.manager.load_users()
            users[self.current_user.username].balance = self.current_user.balance
            self.manager.save_all_users(users)

            self.wallet_label.config(text=f"موجودی کیف پول شما: {self.current_user.balance} تومان")
            messagebox.showinfo("موفقیت", "کیف پول با موفقیت شارژ شد.")
            self.charge_entry.delete(0, tk.END)
        except AssertionError as e:
            messagebox.showerror("خطای منطقی برنامه", str(e))
        except ValueError:
            messagebox.showerror("خطا", "لطفاً یک عدد معتبر وارد کنید.")

    def buy_product_action(self):
        selected_item = self.tree.selection()
        if not selected_item:
            messagebox.showwarning("اخطار", "لطفاً ابتدا یک کالا را از جدول انتخاب کنید.")
            return

        try:
            qty = int(self.qty_entry.get())
            assert qty > 0, "تعداد خرید باید بیشتر از صفر باشد!"
            
            # پیدا کردن اطلاعات کالای انتخاب شده از روی جدول
            item_values = self.tree.item(selected_item, "values")
            p_id = item_values[0]

            products = self.manager.load_products()
            product = products[p_id]

            # محاسبه قیمت کل
            total_price = product.price * qty

           
            product.reduce_stock(qty)
            self.current_user.withdraw(total_price)

            # ذخیره تغییرات انبار و پول کاربر در فایل‌های مربوطه
            self.manager.save_all_products(products)
            
            users = self.manager.load_users()
            users[self.current_user.username].balance = self.current_user.balance
            self.manager.save_all_users(users)

            # ثبت فاکتور نهایی خرید در دیتابیس سفارشات
            self.manager.log_order(self.current_user.username, p_id, qty, total_price)

            # بروزرسانی ظاهر برنامه
            self.wallet_label.config(text=f"موجودی کیف پول شما: {self.current_user.balance} تومان")
            self.refresh_product_table()
            messagebox.showinfo("خرید موفق", f"خرید شما با موفقیت انجام شد!\nمبلغ کسر شده: {total_price} تومان")

        except AssertionError as e:
            # صید کردن پیام ارور های اسرت و نمایش به صورت پاپ‌آپ
            messagebox.showerror("خطای بازدارنده (Defensive Error)", str(e))
        except ValueError:
            messagebox.showerror("خطا", "لطفاً تعداد را به صورت عدد وارد کنید.")

# ----------------- اجرای اصلی برنامه -----------------
if __name__ == "__main__":
    root = tk.Tk()
    app = StoreApp(root)
    root.mainloop()