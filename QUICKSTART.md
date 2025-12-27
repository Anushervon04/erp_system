# ERP System - Quick Start Guide

## Тезкорӣ оғоз

### 1. Насб

```bash
# Барномаро кушоед
cd erp_system

# Virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux/Mac
source .venv/bin/activate

# Насби бастаҳо
pip install -r requirements.txt
```

### 2. Омодасозии база

```bash
# Миграцияҳо
python manage.py makemigrations
python manage.py migrate

# Супер корбар (director)
python manage.py createsuperuser
# Username: admin
# Password: (парол интихоб кунед)
```

### 3. Оғози сервер

```bash
python manage.py runserver
```

Бо браузер ба http://127.0.0.1:8000 равед.

## Маълумоти демонстратсионӣ

Ба системаи admin равед: http://127.0.0.1:8000/admin

Корбарони нав созед:
- Username: worker1, Парол: 1234, Нақш: Worker
- Username: delivery1, Парол: 1234, Нақш: Delivery
- Username: bugalter1, Парол: 1234, Нақш: Bugalter

## Вазифаҳои асосӣ

1. **Объект сохтан**: Objects → + Объекти нав
2. **Маҳсулот илова**: Products → + Маҳсулоти нав
3. **Заказ сохтан**: Orders → + Закази нав
4. **Расход сабт**: Expenses → + Расходи нав
5. **Задания гузоштан**: Tasks → + Заданияи нав

## Daily Check-in (Linux/Mac)

```bash
# Crontab
crontab -e

# Илова кунед:
30 8 * * * cd /path/to/erp_system && .venv/bin/python manage.py create_daily_checkins
0 10 * * * cd /path/to/erp_system && .venv/bin/python manage.py check_missed_checkins
```

## Дастгирӣ

Агар саволҳо доред, ба файли README.md нигаред.

Муваффақ бошед! 🚀
