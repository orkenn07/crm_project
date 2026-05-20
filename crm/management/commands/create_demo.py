from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from crm.models import Client, Deal, Task, Activity
from django.utils import timezone
import datetime


class Command(BaseCommand):
    help = 'Create demo data for CRM'

    def handle(self, *args, **kwargs):
        # Create superuser
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write('Created user: admin / admin123')

        # Create clients
        clients_data = [
            {'name': 'Алмас Бекенов', 'company': 'ТехноСтарт', 'email': 'almas@technostart.kz', 'phone': '+7 701 234-56-78', 'status': 'active', 'source': 'Сайт'},
            {'name': 'Динара Сейткали', 'company': 'GreenShop', 'email': 'dinara@greenshop.kz', 'phone': '+7 702 345-67-89', 'status': 'prospect', 'source': 'Реклама'},
            {'name': 'Нурлан Ахметов', 'company': 'LogiTrans KZ', 'email': 'nurlan@logitrans.kz', 'phone': '+7 705 456-78-90', 'status': 'lead', 'source': 'Реферал'},
            {'name': 'Айгерим Жакупова', 'company': 'Fashion Hub', 'email': 'aigul@fashionhub.kz', 'phone': '+7 707 567-89-01', 'status': 'active', 'source': 'Instagram'},
            {'name': 'Серик Касымов', 'company': 'BuildMax', 'email': 'serik@buildmax.kz', 'phone': '+7 777 678-90-12', 'status': 'inactive', 'source': 'Выставка'},
        ]

        admin = User.objects.get(username='admin')
        clients = []
        for data in clients_data:
            c, _ = Client.objects.get_or_create(email=data['email'], defaults={**data, 'assigned_to': admin})
            clients.append(c)
            self.stdout.write(f'  Client: {c.name}')

        # Create deals
        deals_data = [
            {'title': 'Внедрение CRM системы', 'client': clients[0], 'amount': 450000, 'stage': 'proposal', 'probability': 70},
            {'title': 'Разработка интернет-магазина', 'client': clients[1], 'amount': 280000, 'stage': 'negotiation', 'probability': 50},
            {'title': 'Логистическое ПО', 'client': clients[2], 'amount': 620000, 'stage': 'new', 'probability': 20},
            {'title': 'Дизайн брендбука', 'client': clients[3], 'amount': 95000, 'stage': 'won', 'probability': 100},
            {'title': 'Обслуживание оборудования', 'client': clients[4], 'amount': 180000, 'stage': 'lost', 'probability': 0},
        ]

        deals = []
        for data in deals_data:
            d, _ = Deal.objects.get_or_create(
                title=data['title'],
                defaults={
                    **data,
                    'assigned_to': admin,
                    'expected_close': timezone.now().date() + datetime.timedelta(days=30)
                }
            )
            deals.append(d)

        # Create tasks
        today = timezone.now().date()
        tasks_data = [
            {'title': 'Отправить коммерческое предложение', 'client': clients[0], 'deal': deals[0], 'priority': 'high', 'due_date': today},
            {'title': 'Провести демо продукта', 'client': clients[1], 'deal': deals[1], 'priority': 'medium', 'due_date': today + datetime.timedelta(days=2)},
            {'title': 'Уточнить требования к ТЗ', 'client': clients[2], 'priority': 'medium', 'due_date': today + datetime.timedelta(days=5)},
            {'title': 'Подписать договор', 'client': clients[3], 'deal': deals[3], 'priority': 'high', 'due_date': today - datetime.timedelta(days=1), 'status': 'done'},
            {'title': 'Позвонить клиенту', 'client': clients[4], 'priority': 'low', 'due_date': today - datetime.timedelta(days=3)},
        ]

        for data in tasks_data:
            status = data.pop('status', 'todo')
            t, _ = Task.objects.get_or_create(title=data['title'], defaults={**data, 'assigned_to': admin, 'status': status})

        # Create activities
        activities = [
            {'client': clients[0], 'deal': deals[0], 'activity_type': 'call', 'description': 'Первичный звонок, обсудили потребности в CRM', 'created_by': admin},
            {'client': clients[1], 'deal': deals[1], 'activity_type': 'meeting', 'description': 'Встреча в офисе, показали демо платформы', 'created_by': admin},
            {'client': clients[2], 'activity_type': 'email', 'description': 'Отправили презентацию продукта', 'created_by': admin},
            {'client': clients[3], 'deal': deals[3], 'activity_type': 'note', 'description': 'Клиент доволен работой, возможен повторный заказ', 'created_by': admin},
        ]

        for data in activities:
            Activity.objects.get_or_create(
                client=data['client'],
                description=data['description'],
                defaults=data
            )

        self.stdout.write(self.style.SUCCESS('\n✓ Demo data created! Login: admin / admin123'))
