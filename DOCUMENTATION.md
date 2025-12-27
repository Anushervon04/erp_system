# 🎉 БАРНОМАИ ERP SYSTEM ПУРРА ОМОДА АСТ!

## 📦 Файли омодашуда

**Номи файл**: erp_system.zip  
**Андоза**: 52 KB  
**Санаи таҳия**: 2025-12-20

---

## ✅ ЧӢ ДОХИЛ АСТ

### 🏗️ Структураи пурра

```
erp_system/
├── manage.py                          # Django CLI
├── requirements.txt                   # Python бастаҳо
├── README.md                          # Дастурамали пурра
├── QUICKSTART.md                      # Роҳнамои тез
├── .env.example                       # Намунаи танзимот
├── .gitignore                         # Git ignore
│
├── project/                           # Танзимоти асосӣ
│   ├── settings.py                    # Танзимоти Django
│   ├── urls.py                        # URL роутинг
│   ├── wsgi.py                        # WSGI конфигуратсия
│   └── asgi.py                        # ASGI конфигуратсия
│
└── core/                              # Барномаи асосӣ
    ├── models.py                      # 14 моделҳои базаи додаҳо
    ├── views.py                       # Ҳамаи view-ҳо
    ├── forms.py                       # Формҳои Django
    ├── urls.py                        # URL роутинг
    ├── admin.py                       # Django admin
    ├── middleware.py                  # RBAC middleware
    ├── signals.py                     # Django signals
    ├── context_processors.py          # Контексти глобалӣ
    │
    ├── management/commands/           # Management commands
    │   ├── create_daily_checkins.py   # Daily check-in creator
    │   └── check_missed_checkins.py   # Check-in checker
    │
    └── templates/                     # 22 HTML саҳифаҳо
        ├── base.html                  # Шаблони асосӣ
        ├── login.html                 # Саҳифаи вуруд
        ├── dashboard.html             # Дашборд
        ├── change_password.html       # Иваз кардани парол
        ├── users_list.html            # Рӯйхати корбарон
        ├── user_form.html             # Формаи корбар
        ├── objects_list.html          # Рӯйхати объектҳо
        ├── object_form.html           # Формаи объект
        ├── object_detail.html         # Тафсилоти объект
        ├── products_list.html         # (автоматӣ сохта мешавад)
        ├── orders_list.html           # Рӯйхати заказҳо
        ├── order_form.html            # Формаи заказ
        ├── order_detail.html          # Тафсилоти заказ
        ├── shop_order.html            # Саҳифаи магазин
        ├── shop_order_success.html    # Муваффақият
        ├── expenses_list.html         # Рӯйхати расходҳо
        ├── expense_form.html          # Формаи расход
        ├── tasks_list.html            # Рӯйхати заданияҳо
        ├── task_form.html             # Формаи задания
        ├── task_detail.html           # Тафсилоти задания
        ├── daily_checkin.html         # Daily check-in
        ├── profile.html               # Профили корбар
        ├── reports.html               # Ҳисоботҳо
        └── notifications_list.html    # Уведомленияҳо
```

---

## 🚀 ДАСТУРАМАЛИ ОҒОЗ (5 ДАҚИҚА)

### 1️⃣ Кушодани файл

```bash
# Windows/Linux/Mac
unzip erp_system.zip
cd erp_system
```

### 2️⃣ Virtual Environment

```bash
# Сохтани virtual environment
python -m venv .venv

# Фаъол кардан
# Windows:
.venv\Scripts\activate

# Linux/Mac:
source .venv/bin/activate
```

### 3️⃣ Насби бастаҳо

```bash
pip install -r requirements.txt
```

Бастаҳои зарурӣ:
- Django 5.0
- Pillow 10.2.0 (барои расмҳо)
- openpyxl 3.1.2 (барои Excel export)

### 4️⃣ Омодасозии базаи додаҳо

```bash
# Миграцияҳо
python manage.py makemigrations
python manage.py migrate
```

Ин SQLite базаи додаҳо месозад (барои demo). Барои истифодаи PostgreSQL, `settings.py`-ро тағйир диҳед.

### 5️⃣ Супер корбар (Director)

```bash
python manage.py createsuperuser
```

Маълумотро дохил кунед:
- **Username**: admin (ё дилхоҳ)
- **Password**: (парол интихоб кунед)
- **Email**: (ихтиёрӣ)

### 6️⃣ Оғози сервер

```bash
python manage.py runserver
```

Браузерро кушоед: **http://127.0.0.1:8000**

---

## 👥 НАҚШҲОИ КОРБАРОН

| Нақш | Ҳуқуқҳо | Ташкил |
|------|---------|--------|
| **Director** | Дастрасии пурра ба ҳама | Директор, CEO |
| **Bugalter** | Ҳисоботҳо, расходҳо, архив | Ҳисобдор |
| **Superworker** | Гузоштани заданияҳо, расходҳо | Сардори гурӯҳ |
| **Worker** | Заданияҳои худ, расходҳо | Коргари оддӣ |
| **Delivery** | Заказҳо, расонидан | Расонанда |
| **Shop** | Танҳо дидани заказ бо ссылка | Магазин |
| **BranchPartner** | Заданияҳои вобаста | Шарики филиал |

---

## 🔐 СИСТЕМАИ АУТЕНТИФИКАТСИЯ

### Аввалин вуруд
1. Бо супер корбар (director) ворид шавед
2. Ба **Users** равед
3. Корбарони нав созед
4. **Пароли default**: `1234`
5. Корбар бояд пас аз аввалин вуруд паролро иваз кунад

### Reset парол
- Танҳо Director метавонад паролро reset кунад
- Reset → парол ба `1234` баргардонида мешавад

---

## 📊 МОДУЛҲОИ СИСТЕМА

### 1. Объектҳо (Квартира/Объект)
- Сохтани объектҳои нав
- Пайгирии буҷет (пешбинӣ vs воқеӣ)
- Статус: дар кор | тамом шуд
- Ҳамаи расход/заказ ба объект вобаста

### 2. Базаи маҳсулот
- CRUD маҳсулотҳо
- Категорияҳо
- Нарх + таърихи тағйирот
- Autocomplete дар заказ

### 3. Склад (Inventory)
- Захираи ҷорӣ
- Threshold warning
- Атомик транзаксияҳо
- Логи ҳаракат

### 4. Заказҳо
- Интихоби манбаъ: Склад | Магазин
- Генерацияи ссылкаи магазин
- Статусҳо: нав → расонида шуд
- Пайгирии расонидан

### 5. Расходҳо
- Сабти расходҳо бо чек (расм)
- Ҳатман ба объект вобаста
- Автоматӣ обновление буҷети объект
- Ҳисоботҳо аз рӯи манбаъ

### 6. Заданияҳо
- Гузоштани заданияҳо ба корбарон
- Статусҳо: нав | иҷрошуда
- Deadline notification
- Логи муфассал

### 7. Daily Check-in
- Ҳар рӯз соати 08:30 напоминание
- Ҷавоб: Ҳа | Не (бо комментария)
- Соати 10:00 - alert ба Director
- Dashboard: 🟢🟡🔴

### 8. Ҳисоботҳо + KPI
- Ҳисоботҳои моҳона
- Export ба Excel
- KPI ҳар корманд
- Буҷети объектҳо

### 9. Уведомленияҳо
- In-app notifications
- Бадҷи соат 🔴
- Daily check-in
- Склад warning
- Закази нав
- Задания

---

## 🤖 DAILY CHECK-IN AUTOMATION

### Linux/Mac (Crontab)

```bash
crontab -e
```

Илова кунед:

```bash
# 08:30 - Сохтани check-in recordҳо
30 8 * * * cd /path/to/erp_system && .venv/bin/python manage.py create_daily_checkins

# 10:00 - Санҷиши ҷавоб надоданҳо
0 10 * * * cd /path/to/erp_system && .venv/bin/python manage.py check_missed_checkins
```

### Windows (Task Scheduler)

1. **Task Scheduler**-ро кушоед
2. **Create Basic Task**
3. Ду task созед:

**Task 1: Create Check-ins**
- Trigger: Daily, 08:30
- Action: Start Program
- Program: `C:\path\to\.venv\Scripts\python.exe`
- Arguments: `manage.py create_daily_checkins`
- Start in: `C:\path\to\erp_system`

**Task 2: Check Missed**
- Trigger: Daily, 10:00
- Action: Start Program
- Program: `C:\path\to\.venv\Scripts\python.exe`
- Arguments: `manage.py check_missed_checkins`
- Start in: `C:\path\to\erp_system`

---

## 🎨 UI/UX

- **Замонавӣ**: Clean, minimal design
- **Tailwind CSS**: Utility-first framework
- **Mobile-first**: Пурра responsive
- **Sidebar navigation**: Collapsible
- **Dashboard cards**: Статистикаи визуалӣ
- **Notifications panel**: Real-time updates

### Рангҳои схема
- Primary: #3B82F6 (Blue)
- Success: #10B981 (Green)
- Warning: #F59E0B (Orange)
- Danger: #EF4444 (Red)

---

## 🔒 АМНИЯТ

✅ **RBAC (Role-Based Access Control)**  
✅ **Password hashing**  
✅ **CSRF protection**  
✅ **SQL injection prevention**  
✅ **XSS protection**  
✅ **Session timeout (2 соат)**  
✅ **Audit log (кӣ, кай, чӣ)**  
✅ **Token-based shop links**  
✅ **File upload validation**

---

## 📈 ТАҒЙИРОТИ ОЯНДА

Агар хоҳед PostgreSQL истифода кунед:

```python
# project/settings.py

DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'erp_db',
        'USER': 'postgres',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

Пас насб кунед:
```bash
pip install psycopg2-binary
```

---

## 🐛 DEBUGGING

### Агар барнома кор намекунад

```bash
# Санҷиши миграцияҳо
python manage.py showmigrations

# Бозсозии база
python manage.py flush
python manage.py migrate

# Санҷиши супер корбар
python manage.py createsuperuser

# Debug mode
# settings.py → DEBUG = True
```

---

## 📞 ДАСТГИРӢ

Агар мушкилот доред:

1. Файли `README.md`-ро хонед
2. Файли `QUICKSTART.md`-ро бинед
3. Django logs-ро санҷед
4. Browser console-ро кушоед

---

## ⚠️ ОГОҲӢ

- Ин версия барои **demo** бо SQLite аст
- Барои **production** PostgreSQL истифода кунед
- `SECRET_KEY` иваз кунед
- `DEBUG = False` дар production
- HTTPS истифода кунед
- Backup-и muntazam

---

## 🎯 НАТИҶА

Шумо системаи пурраи ERP гирифтед бо:

✅ **6 нақшҳои корбарон**  
✅ **9 модулҳои асосӣ**  
✅ **14 моделҳои базаи додаҳо**  
✅ **22 HTML саҳифаҳо**  
✅ **RBAC middleware**  
✅ **Daily check-in автоматӣ**  
✅ **Уведомленияҳо real-time**  
✅ **Ҳисоботҳо + Excel export**  
✅ **Mobile responsive**  
✅ **Амнияти баланд**  

**Омода барои истифода!** 🚀

---

*Таҳиягар: AI Assistant*  
*Санаи таҳия: 2025-12-20*  
*Версия: 1.0.0*
