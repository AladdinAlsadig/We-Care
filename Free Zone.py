from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
import smtplib
from email.message import EmailMessage


app = Flask(__name__)
app.secret_key = 'supersecretkey'


# ===== مسؤول النظام =====
ADMIN_NAME = "Aladdin Alsadig"
ADMIN_EMAIL = "aladdinalsadig486@gmail.com"
ADMIN_PASSWORD_HASH = generate_password_hash("123456")


# ===== قائمة المستخدمين =====
users = []


# ===== بيانات الاتصال =====
CONTACT_DATA = {
    "email": "aladdinalsadig486@gmail.com",
    "phone": "+201142965306",
    "address": "أمدرمان، السودان",
    "facebook": "https://www.facebook.com/share/16W586tqjZ/?mibextid=wwXIfr",
    "whatsapp": "+201142965306"
}


# ===== الصفحة الأولية =====
@app.route('/')
def index():
    return render_template('index.html')


# ===== صفحة الواجهة الترحيبية =====
@app.route('/landing')
def landing():
    return render_template('landing.html')


# ===== صفحة الخدمات / المنتجات =====
@app.route('/services')
def services():
    query = request.args.get('query', '').lower()
    products = {
        "معدات الفحص والتشخيص": [
            {
                "name": "أجهزة قياس الضغط",
                "image": "bp.png",
                "description": "لقياس ضغط الدم بدقة."
            },
            {
                "name": "أجهزة قياس السكر",
                "image": "sugar.png",
                "description": "لتحليل السكر في الدم."
            },
            {
                "name": "سماعات الطبيب",
                "image": "stethoscope.png",
                "description": "للفحص الطبي."
            },
            {
                "name": "ترمومترات",
                "image": "thermometer.png",
                "description": "لقياس درجة الحرارة."
            }
        ],
        "مستلزمات العناية المنزلية": [
            {
                "name": "كمامات طبية",
                "image": "mask.png",
                "description": "حماية من الجراثيم."
            },
            {
                "name": "قفازات لاتكس",
                "image": "gloves.png",
                "description": "للوقاية عند التعامل مع المرضى."
            },
            {
                "name": "معقمات اليدين",
                "image": "sanitizer.png",
                "description": "لتعقيم اليدين بسهولة."
            },
            {
                "name": "شاش وقطن طبي",
                "image": "cotton.png",
                "description": "لعناية الجروح."
            }
        ],
        "معدات دعم الحركة والتأهيل": [
            {
                "name": "كراسي متحركة",
                "image": "wheelchair.png",
                "description": "للمساعدة على الحركة."
            },
            {
                "name": "عكازات ومشايات",
                "image": "crutches.png",
                "description": "دعم للمشي."
            },
            {
                "name": "أحزمة دعم الظهر والرقبة",
                "image": "belt.png",
                "description": "لتخفيف الألم والدعم."
            }
        ]
    }

    if query:
        filtered = {}
        for category, items in products.items():
            filtered_items = [item for item in items if query in item['name'].lower()]
            if filtered_items:
                filtered[category] = filtered_items
        products = filtered

    return render_template('services.html', products=products)


# ===== صفحة الاتصال =====
@app.route('/contact')
def contact():
    return render_template('contact.html', contact=CONTACT_DATA)


# ===== تسجيل مستخدم جديد =====
@app.route('/register', methods=['GET', 'POST'])
def register():
    message = None

    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']

        if any(u['email'] == email for u in users):
            message = "البريد مستخدم مسبقاً!"
        else:
            users.append({
                "username": username,
                "email": email,
                "password": generate_password_hash(password)
            })
            message = "تم التسجيل بنجاح!"

    return render_template('register.html', message=message)


# ===== تسجيل الدخول =====
@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        if email == ADMIN_EMAIL and check_password_hash(ADMIN_PASSWORD_HASH, password):
            session['admin'] = True
            return redirect(url_for('dashboard'))

        user = next((u for u in users if u['email'] == email), None)
        if user and check_password_hash(user['password'], password):
            session['user'] = user
            return redirect(url_for('landing'))

        error = "البريد أو كلمة المرور خاطئة"

    return render_template('login.html', error=error)


# ===== تعديل الملف الشخصي =====
@app.route('/edit-profile', methods=['GET', 'POST'])
def edit_profile():
    if 'user' not in session:
        return redirect(url_for('login'))

    user = session['user']
    message = None

    if request.method == 'POST':
        new_username = request.form['username']
        new_email = request.form['email']
        new_password = request.form['password']

        user['username'] = new_username
        user['email'] = new_email
        if new_password:
            user['password'] = generate_password_hash(new_password)

        session['user'] = user
        message = "تم تحديث بياناتك بنجاح!"

    return render_template('edit_profile.html', user=user, message=message)


# ===== استعادة كلمة المرور =====
@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    message_sent = False

    if request.method == 'POST':
        email = request.form['email']
        user = None

        if email == ADMIN_EMAIL:
            user = {"password": ADMIN_PASSWORD_HASH, "email": ADMIN_EMAIL}
        else:
            user = next((u for u in users if u['email'] == email), None)

        if user:
            msg = EmailMessage()
            msg.set_content("استعادة كلمة المرور الخاصة بك.")
            msg['Subject'] = "استعادة كلمة المرور - We Care"
            msg['From'] = "your_email@gmail.com"
            msg['To'] = email
            try:
                with smtplib.SMTP_SSL('smtp.gmail.com', 465) as smtp:
                    smtp.login("your_email@gmail.com", "your_app_password")
                    smtp.send_message(msg)
                message_sent = True
            except smtplib.SMTPException:
                message_sent = False

    return render_template('forgot_password.html', sent=message_sent)


# ===== لوحة تحكم المسؤول =====
@app.route('/dashboard')
def dashboard():
    if session.get('admin'):
        return render_template(
            'admin/admin_dashboard.html',
            users=users,
            admin_name=ADMIN_NAME
        )
    return redirect(url_for('login'))


# ===== تسجيل الخروج =====
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))


if __name__ == '__main__':
    app.run(debug=True)
