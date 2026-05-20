#!/bin/bash
# SmallBiz CRM — Setup Script
set -e

echo "=== SmallBiz CRM Setup ==="
echo ""

# Install Django
echo "1. Устанавливаем Django..."
pip install django --break-system-packages -q

# Run migrations
echo "2. Создаём базу данных..."
python manage.py migrate

# Create demo data
echo "3. Загружаем демо-данные..."
python manage.py create_demo

echo ""
echo "=== Готово! ==="
echo ""
echo "  Логин:  admin"
echo "  Пароль: admin123"
echo ""
echo "Запустите сервер: python manage.py runserver"
echo "Откройте: http://127.0.0.1:8000"
