from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Sum, Count, Q
from django.utils import timezone
from .models import Client, Deal, Task, Activity
from .forms import ClientForm, DealForm, TaskForm, ActivityForm


@login_required
def dashboard(request):
    today = timezone.now().date()
    clients_count = Client.objects.count()
    active_deals = Deal.objects.exclude(stage__in=['won', 'lost'])
    total_pipeline = active_deals.aggregate(total=Sum('amount'))['total'] or 0
    won_deals = Deal.objects.filter(stage='won')
    won_amount = won_deals.aggregate(total=Sum('amount'))['total'] or 0
    overdue_tasks = Task.objects.filter(due_date__lt=today, status__in=['todo', 'in_progress'])
    tasks_today = Task.objects.filter(due_date=today, status__in=['todo', 'in_progress'])
    recent_activities = Activity.objects.select_related('client', 'created_by')[:8]
    upcoming_tasks = Task.objects.filter(
        status__in=['todo', 'in_progress'],
        due_date__gte=today
    ).select_related('client')[:5]

    deals_by_stage = {
        'new': Deal.objects.filter(stage='new').count(),
        'negotiation': Deal.objects.filter(stage='negotiation').count(),
        'proposal': Deal.objects.filter(stage='proposal').count(),
        'won': Deal.objects.filter(stage='won').count(),
        'lost': Deal.objects.filter(stage='lost').count(),
    }

    context = {
        'clients_count': clients_count,
        'total_pipeline': total_pipeline,
        'won_amount': won_amount,
        'active_deals_count': active_deals.count(),
        'overdue_tasks_count': overdue_tasks.count(),
        'tasks_today_count': tasks_today.count(),
        'recent_activities': recent_activities,
        'upcoming_tasks': upcoming_tasks,
        'deals_by_stage': deals_by_stage,
    }
    return render(request, 'crm/dashboard.html', context)


# ── Clients ──────────────────────────────────────────────────────────────────

@login_required
def client_list(request):
    q = request.GET.get('q', '')
    status = request.GET.get('status', '')
    clients = Client.objects.all()
    if q:
        clients = clients.filter(Q(name__icontains=q) | Q(email__icontains=q) | Q(phone__icontains=q) | Q(company__icontains=q))
    if status:
        clients = clients.filter(status=status)
    return render(request, 'crm/client_list.html', {'clients': clients, 'q': q, 'status': status})


@login_required
def client_detail(request, pk):
    client = get_object_or_404(Client, pk=pk)
    deals = client.deals.all()
    tasks = client.tasks.all()
    activities = client.activities.select_related('created_by').all()
    activity_form = ActivityForm(initial={'client': client})
    if request.method == 'POST':
        activity_form = ActivityForm(request.POST)
        if activity_form.is_valid():
            act = activity_form.save(commit=False)
            act.client = client
            act.created_by = request.user
            act.save()
            messages.success(request, 'Активность добавлена.')
            return redirect('client_detail', pk=pk)
    return render(request, 'crm/client_detail.html', {
        'client': client, 'deals': deals, 'tasks': tasks,
        'activities': activities, 'activity_form': activity_form,
    })


@login_required
def client_create(request):
    form = ClientForm(request.POST or None)
    if form.is_valid():
        client = form.save(commit=False)
        client.assigned_to = request.user
        client.save()
        messages.success(request, f'Клиент «{client.name}» создан.')
        return redirect('client_detail', pk=client.pk)
    return render(request, 'crm/client_form.html', {'form': form, 'title': 'Новый клиент'})


@login_required
def client_edit(request, pk):
    client = get_object_or_404(Client, pk=pk)
    form = ClientForm(request.POST or None, instance=client)
    if form.is_valid():
        form.save()
        messages.success(request, 'Клиент обновлён.')
        return redirect('client_detail', pk=pk)
    return render(request, 'crm/client_form.html', {'form': form, 'title': 'Редактировать клиента', 'client': client})


@login_required
def client_delete(request, pk):
    client = get_object_or_404(Client, pk=pk)
    if request.method == 'POST':
        name = client.name
        client.delete()
        messages.success(request, f'Клиент «{name}» удалён.')
        return redirect('client_list')
    return render(request, 'crm/confirm_delete.html', {'object': client, 'type': 'клиента'})


# ── Deals ─────────────────────────────────────────────────────────────────────

@login_required
def deal_list(request):
    q = request.GET.get('q', '')
    stage = request.GET.get('stage', '')
    deals = Deal.objects.select_related('client', 'assigned_to')
    if q:
        deals = deals.filter(Q(title__icontains=q) | Q(client__name__icontains=q))
    if stage:
        deals = deals.filter(stage=stage)
    return render(request, 'crm/deal_list.html', {'deals': deals, 'q': q, 'stage': stage})


@login_required
def deal_detail(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    tasks = deal.tasks.all()
    activities = deal.activities.select_related('created_by').all()
    return render(request, 'crm/deal_detail.html', {'deal': deal, 'tasks': tasks, 'activities': activities})


@login_required
def deal_create(request):
    client_id = request.GET.get('client')
    initial = {}
    if client_id:
        initial['client'] = client_id
    form = DealForm(request.POST or None, initial=initial)
    if form.is_valid():
        deal = form.save(commit=False)
        deal.assigned_to = request.user
        deal.save()
        messages.success(request, f'Сделка «{deal.title}» создана.')
        return redirect('deal_detail', pk=deal.pk)
    return render(request, 'crm/deal_form.html', {'form': form, 'title': 'Новая сделка'})


@login_required
def deal_edit(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    form = DealForm(request.POST or None, instance=deal)
    if form.is_valid():
        form.save()
        messages.success(request, 'Сделка обновлена.')
        return redirect('deal_detail', pk=pk)
    return render(request, 'crm/deal_form.html', {'form': form, 'title': 'Редактировать сделку', 'deal': deal})


@login_required
def deal_delete(request, pk):
    deal = get_object_or_404(Deal, pk=pk)
    if request.method == 'POST':
        title = deal.title
        deal.delete()
        messages.success(request, f'Сделка «{title}» удалена.')
        return redirect('deal_list')
    return render(request, 'crm/confirm_delete.html', {'object': deal, 'type': 'сделку'})


# ── Tasks ─────────────────────────────────────────────────────────────────────

@login_required
def task_list(request):
    status = request.GET.get('status', '')
    priority = request.GET.get('priority', '')
    today = timezone.now().date()
    tasks = Task.objects.select_related('client', 'assigned_to')
    if status:
        tasks = tasks.filter(status=status)
    if priority:
        tasks = tasks.filter(priority=priority)
    return render(request, 'crm/task_list.html', {
        'tasks': tasks, 'status': status, 'priority': priority, 'today': today
    })


@login_required
def task_create(request):
    client_id = request.GET.get('client')
    deal_id = request.GET.get('deal')
    initial = {}
    if client_id:
        initial['client'] = client_id
    if deal_id:
        initial['deal'] = deal_id
    form = TaskForm(request.POST or None, initial=initial)
    if form.is_valid():
        task = form.save(commit=False)
        task.assigned_to = request.user
        task.save()
        messages.success(request, 'Задача создана.')
        return redirect('task_list')
    return render(request, 'crm/task_form.html', {'form': form, 'title': 'Новая задача'})


@login_required
def task_edit(request, pk):
    task = get_object_or_404(Task, pk=pk)
    form = TaskForm(request.POST or None, instance=task)
    if form.is_valid():
        form.save()
        messages.success(request, 'Задача обновлена.')
        return redirect('task_list')
    return render(request, 'crm/task_form.html', {'form': form, 'title': 'Редактировать задачу', 'task': task})


@login_required
def task_toggle(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if task.status == 'done':
        task.status = 'todo'
    else:
        task.status = 'done'
    task.save()
    return redirect(request.META.get('HTTP_REFERER', 'task_list'))


@login_required
def task_delete(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Задача удалена.')
        return redirect('task_list')
    return render(request, 'crm/confirm_delete.html', {'object': task, 'type': 'задачу'})
