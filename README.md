# SmallBiz CRM

CRM-система для малого бизнеса на Django. Тёмная тема, на русском языке.

## Возможности
- 👥 **Клиенты** — база клиентов со статусами (лид → активный)
- 💰 **Сделки** — воронка продаж с суммами и стадиями
- ✅ **Задачи** — управление задачами с приоритетами и дедлайнами
- 📋 **Активности** — история звонков, встреч, писем
- 📊 **Дашборд** — обзор ключевых метрик и воронки
- 🔐 Авторизация пользователей

## Быстрый старт

```bash
cd crm_project
pip install django
bash setup.sh
python manage.py runserver
```

Откройте: http://127.0.0.1:8000  
Логин: `admin` / Пароль: `admin123`

## Структура проекта

```
crm_project/
├── crm/                    # Основное приложение
│   ├── models.py           # Client, Deal, Task, Activity
│   ├── views.py            # Все представления
│   ├── forms.py            # Формы
│   ├── urls.py             # URL-маршруты
│   ├── admin.py            # Панель администратора
│   └── management/
│       └── commands/
│           └── create_demo.py  # Демо-данные
├── crm_project/
│   ├── settings.py         # Настройки Django
│   └── urls.py             # Главные URL
├── templates/crm/          # HTML-шаблоны
├── static/css/style.css    # Стили
├── manage.py
└── setup.sh                # Скрипт установки
```

## Технологии
- Python 3.x
- Django 4.x+
- SQLite (легко переключить на PostgreSQL)
- Чистый CSS (без Bootstrap/Tailwind)
- IBM Plex Sans + IBM Plex Mono

## Продакшн

Для production замените в `settings.py`:
```python
DEBUG = False
SECRET_KEY = os.environ.get('SECRET_KEY')
ALLOWED_HOSTS = ['yourdomain.com']
```

И настройте PostgreSQL в `DATABASES`.
