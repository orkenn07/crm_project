from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone


class Client(models.Model):
    STATUS_CHOICES = [
        ('lead', 'Лид'),
        ('prospect', 'Потенциальный'),
        ('active', 'Активный'),
        ('inactive', 'Неактивный'),
    ]

    name = models.CharField(max_length=200, verbose_name='Имя / Компания')
    email = models.EmailField(blank=True, verbose_name='Email')
    phone = models.CharField(max_length=50, blank=True, verbose_name='Телефон')
    company = models.CharField(max_length=200, blank=True, verbose_name='Компания')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='lead', verbose_name='Статус')
    source = models.CharField(max_length=100, blank=True, verbose_name='Источник')
    notes = models.TextField(blank=True, verbose_name='Заметки')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='clients', verbose_name='Ответственный')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создан')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлён')

    class Meta:
        verbose_name = 'Клиент'
        verbose_name_plural = 'Клиенты'
        ordering = ['-created_at']

    def __str__(self):
        return self.name


class Deal(models.Model):
    STAGE_CHOICES = [
        ('new', 'Новая'),
        ('negotiation', 'Переговоры'),
        ('proposal', 'Предложение'),
        ('won', 'Выиграна'),
        ('lost', 'Проиграна'),
    ]

    title = models.CharField(max_length=200, verbose_name='Название сделки')
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='deals', verbose_name='Клиент')
    amount = models.DecimalField(max_digits=12, decimal_places=2, default=0, verbose_name='Сумма (₸)')
    stage = models.CharField(max_length=20, choices=STAGE_CHOICES, default='new', verbose_name='Стадия')
    probability = models.IntegerField(default=0, verbose_name='Вероятность (%)')
    expected_close = models.DateField(null=True, blank=True, verbose_name='Ожидаемое закрытие')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='deals', verbose_name='Ответственный')
    notes = models.TextField(blank=True, verbose_name='Заметки')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создана')
    updated_at = models.DateTimeField(auto_now=True, verbose_name='Обновлена')

    class Meta:
        verbose_name = 'Сделка'
        verbose_name_plural = 'Сделки'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} — {self.client.name}"


class Task(models.Model):
    PRIORITY_CHOICES = [
        ('low', 'Низкий'),
        ('medium', 'Средний'),
        ('high', 'Высокий'),
    ]
    STATUS_CHOICES = [
        ('todo', 'К выполнению'),
        ('in_progress', 'В работе'),
        ('done', 'Выполнено'),
    ]

    title = models.CharField(max_length=200, verbose_name='Задача')
    description = models.TextField(blank=True, verbose_name='Описание')
    client = models.ForeignKey(Client, on_delete=models.SET_NULL, null=True, blank=True,
                                related_name='tasks', verbose_name='Клиент')
    deal = models.ForeignKey(Deal, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='tasks', verbose_name='Сделка')
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True,
                                     related_name='tasks', verbose_name='Ответственный')
    priority = models.CharField(max_length=10, choices=PRIORITY_CHOICES, default='medium', verbose_name='Приоритет')
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='todo', verbose_name='Статус')
    due_date = models.DateField(null=True, blank=True, verbose_name='Срок')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Создана')

    class Meta:
        verbose_name = 'Задача'
        verbose_name_plural = 'Задачи'
        ordering = ['due_date', '-priority']

    def __str__(self):
        return self.title

    @property
    def is_overdue(self):
        if self.due_date and self.status != 'done':
            return self.due_date < timezone.now().date()
        return False


class Activity(models.Model):
    TYPE_CHOICES = [
        ('call', 'Звонок'),
        ('email', 'Email'),
        ('meeting', 'Встреча'),
        ('note', 'Заметка'),
        ('task', 'Задача'),
    ]

    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='activities', verbose_name='Клиент')
    deal = models.ForeignKey(Deal, on_delete=models.SET_NULL, null=True, blank=True,
                              related_name='activities', verbose_name='Сделка')
    activity_type = models.CharField(max_length=10, choices=TYPE_CHOICES, verbose_name='Тип')
    description = models.TextField(verbose_name='Описание')
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, verbose_name='Автор')
    created_at = models.DateTimeField(auto_now_add=True, verbose_name='Дата')

    class Meta:
        verbose_name = 'Активность'
        verbose_name_plural = 'Активности'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.get_activity_type_display()} — {self.client.name}"
