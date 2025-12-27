from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Q, Sum, Count, F
from django.db import transaction
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from datetime import datetime, timedelta
from decimal import Decimal
import openpyxl
from openpyxl.styles import Font, Alignment, PatternFill
from django.db import models
from .models import (
    User, Object, Product, Category, Inventory, InventoryLog,
    Order, Expense, Task, TaskLog, DailyCheckIn, Notification, AuditLog
)
from .forms import (
    LoginForm, ChangePasswordForm, UserForm, ObjectForm,
    ProductForm, CategoryForm, InventoryForm, OrderForm,
    ExpenseForm, TaskForm, DailyCheckInForm, ShopOrderForm
)


# ==================== AUTHENTICATION ====================

def login_view(request):
    """Login view"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            user = authenticate(username=username, password=password)
            
            if user is not None:
                login(request, user)
                
                # Log the login
                AuditLog.objects.create(
                    user=user,
                    action='login',
                    model_name='User',
                    ip_address=request.META.get('REMOTE_ADDR')
                )
                
                if user.must_change_password:
                    messages.warning(request, 'Лутфан паролӣ худро иваз кунед.')
                    return redirect('change_password')
                
                messages.success(request, f'Хуш омадед, {user.username}!')
                return redirect('dashboard')
            else:
                messages.error(request, 'Номи корбар ё парол нодуруст аст.')
        else:
            messages.error(request, 'Маълумотҳои нодуруст.')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})


@login_required
def logout_view(request):
    """Logout view"""
    AuditLog.objects.create(
        user=request.user,
        action='logout',
        model_name='User',
        ip_address=request.META.get('REMOTE_ADDR')
    )
    logout(request)
    messages.success(request, 'Шумо аз система баромадед.')
    return redirect('login')


@login_required
def change_password(request):
    """Change password view"""
    if request.method == 'POST':
        form = ChangePasswordForm(request.POST)
        if form.is_valid():
            old_password = form.cleaned_data['old_password']
            new_password = form.cleaned_data['new_password']
            
            if not request.user.check_password(old_password):
                messages.error(request, 'Паролӣ кунунӣ нодуруст аст.')
            else:
                request.user.set_password(new_password)
                request.user.must_change_password = False
                request.user.save()
                
                # Update session to prevent logout
                from django.contrib.auth import update_session_auth_hash
                update_session_auth_hash(request, request.user)
                
                # Log password change
                AuditLog.objects.create(
                    user=request.user,
                    action='change_password',
                    model_name='User',
                    object_id=request.user.id
                )
                
                messages.success(request, 'Парол бо муваффақият иваз карда шуд.')
                return redirect('dashboard')
    else:
        form = ChangePasswordForm()
    
    return render(request, 'change_password.html', {'form': form})


# ==================== DASHBOARD ====================

@login_required
def dashboard(request):
    user = request.user
    today_date = timezone.now().date()
    context = {
        'today_date': today_date,
        'user': user,
    }

    # Умумии контекст барои ҳама
    if user.role == 'director':
        template = 'dashboard/director.html'
        
        # Статистикаи умумӣ
        context.update({
            'total_users': User.objects.exclude(role='director').count(),
            'objects_count': Object.objects.filter(status='active').count(),
            'completed_objects': Object.objects.filter(status='completed').count(),
            'total_products': Product.objects.count(),
            'low_stock_count': Inventory.objects.filter(quantity__lte=F('threshold')).count(),
            
            # Захоҳишҳо
            'pending_orders': Order.objects.filter(status='new').select_related('object', 'product')[:10],
            'total_pending_orders': Order.objects.filter(status='new').count(),
            
            # Вазифаҳо
            'active_tasks': Task.objects.filter(status='new').select_related('object', 'assigned_to')[:10],
            'total_active_tasks': Task.objects.filter(status='new').count(),
            'completed_tasks_count': Task.objects.filter(status='completed').count(),
            
            # Харҷҳо
            'monthly_expenses': Expense.objects.filter(
                expense_date__month=today_date.month,
                expense_date__year=today_date.year
            ).aggregate(total=Sum('amount'))['total'] or 0,
            
            'daily_expenses': Expense.objects.filter(
                expense_date=today_date
            ).aggregate(total=Sum('amount'))['total'] or 0,
            
            # Ҳазираи умумӣ
            'recent_expenses': Expense.objects.select_related('object', 'created_by').order_by('-expense_date')[:5],
            
            # Check-ins имрӯз
            'todays_checkins': DailyCheckIn.objects.filter(date=today_date).select_related('user'),
            'pending_checkins': DailyCheckIn.objects.filter(
                date=today_date, 
                response_status='pending'
            ).count(),
        })

    elif user.role == 'bugalter':
        template = 'dashboard/bugalter.html'
        
        context.update({
            # Харҷҳои моҳона
            'monthly_expenses': Expense.objects.filter(
                expense_date__month=today_date.month,
                expense_date__year=today_date.year
            ).aggregate(total=Sum('amount'))['total'] or 0,
            
            # Харҷҳои умумӣ
            'total_expenses': Expense.objects.aggregate(total=Sum('amount'))['total'] or 0,
            
            # Харҷҳо аз рӯи манбаъ
            'expenses_by_source': Expense.objects.filter(
                expense_date__month=today_date.month,
                expense_date__year=today_date.year
            ).values('source').annotate(total=Sum('amount')),
            
            # Объектҳо
            'objects_count': Object.objects.filter(status='active').count(),
            'active_objects': Object.objects.filter(status='active'),
            
            # Охирин харҷҳо
            'recent_expenses': Expense.objects.select_related(
                'object', 'category', 'created_by'
            ).order_by('-expense_date')[:15],
            
            # Буҷети объектҳо
            'objects_budget': Object.objects.filter(status='active').annotate(
                remaining=F('planned_budget') - F('actual_budget')
            ),
            
            # Инвентаризатсия
            'low_stock_items': Inventory.objects.filter(
                quantity__lte=F('threshold')
            ).select_related('product')[:10],
        })

    elif user.role == 'delivery':
        template = 'dashboard/delivery.html'
        
        context.update({
            # Захоҳишҳои нав
            'pending_orders': Order.objects.filter(
                status='new'
            ).select_related('object', 'product').order_by('-created_at'),
            
            'pending_count': Order.objects.filter(status='new').count(),
            
            # Расонидаҳои ман
            'my_deliveries_count': Order.objects.filter(delivered_by=user).count(),
            'my_today_deliveries': Order.objects.filter(
                delivered_by=user,
                delivered_at__date=today_date
            ).count(),
            
            # Охирин расонидаҳо
            'recent_deliveries': Order.objects.filter(
                delivered_by=user
            ).select_related('object', 'product').order_by('-delivered_at')[:10],
            
            # Статистикаи моҳона
            'monthly_deliveries': Order.objects.filter(
                delivered_by=user,
                delivered_at__month=today_date.month,
                delivered_at__year=today_date.year
            ).count(),
        })
        
    elif user.role == 'superworker':
        template = 'dashboard/superworker.html'
        
        # Вазифаҳои худ
        my_tasks = Task.objects.filter(assigned_to=user).select_related('object')
        
        # Ҳамаи вазифаҳо (метавонад бубинад ва эҷод кунад)
        all_tasks = Task.objects.select_related('object', 'assigned_to').order_by('-created_at')[:20]
        
        context.update({
            # Вазифаҳои ман
            'my_tasks': my_tasks.order_by('-deadline'),
            'my_total': my_tasks.count(),
            'my_completed': my_tasks.filter(status='completed').count(),
            'my_pending': my_tasks.filter(status='new').count(),
            
            # Ҳамаи вазифаҳо
            'all_tasks': all_tasks,
            'all_tasks_count': Task.objects.count(),
            'all_pending_count': Task.objects.filter(status='new').count(),
            'all_completed_count': Task.objects.filter(status='completed').count(),
            
            # Объектҳо
            'active_objects': Object.objects.filter(status='active'),
            
            # Охирин харҷҳо
            'my_expenses': Expense.objects.filter(
                created_by=user
            ).order_by('-expense_date')[:5],
            
            'monthly_expenses': Expense.objects.filter(
                created_by=user,
                expense_date__month=today_date.month
            ).aggregate(total=Sum('amount'))['total'] or 0,
        })

    elif user.role in ['worker', 'branchpartner']:
        template = 'dashboard/worker.html'
        
        my_tasks = Task.objects.filter(assigned_to=user).select_related('object')
        
        context.update({
            # Вазифаҳои ман
            'my_tasks': my_tasks.order_by('-deadline'),
            'total_tasks': my_tasks.count(),
            'completed_tasks': my_tasks.filter(status='completed').count(),
            'pending_tasks': my_tasks.filter(status='new').count(),
            
            # Вазифаҳои хатмшаванда
            'overdue_tasks': my_tasks.filter(
                status='new',
                deadline__lt=timezone.now()
            ).count(),
            
            # Объектҳои фаъол
            'my_objects': Object.objects.filter(
                tasks__assigned_to=user,
                status='active'
            ).distinct(),
            
            # Харҷҳои ман дар ин моҳ
            'my_monthly_expenses': Expense.objects.filter(
                created_by=user,
                expense_date__month=today_date.month
            ).aggregate(total=Sum('amount'))['total'] or 0,
            
            'recent_expenses': Expense.objects.filter(
                created_by=user
            ).order_by('-expense_date')[:5],
            
            # Check-in имрӯз
            'todays_checkin': DailyCheckIn.objects.filter(
                user=user,
                date=today_date
            ).first(),
        })

    elif user.role == 'shop':
        template = 'dashboard/shop.html'
        
        context.update({
            'message': 'Барои дидани захоҳиш, лутфан истифода баред аз линке, ки ба шумо фиристода шудааст.',
        })

    else:
        template = 'dashboard/default.html'

    return render(request, template, context)


# ==================== USER MANAGEMENT ====================

@login_required
def users_list(request):
    """List all users (Director/Superuser only)"""
    if request.user.role not in ['director'] and not request.user.is_superuser:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    users = User.objects.all().order_by('username')
    
    # Статистика барои ҳар корбар
    users_with_stats = []
    for user in users:
        stats = {
            'user': user,
            'tasks_count': Task.objects.filter(assigned_to=user).count(),
            'completed_tasks': Task.objects.filter(assigned_to=user, status='completed').count(),
            'deliveries_count': Order.objects.filter(delivered_by=user).count(),
            'last_login': user.last_login,
        }
        users_with_stats.append(stats)
    
    return render(request, 'users/users_list.html', {'users_with_stats': users_with_stats})


@login_required
def user_create(request):
    """Create new user"""
    if request.user.role not in ['director'] and not request.user.is_superuser:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = UserForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password('1234')  # Default password
            user.must_change_password = True
            user.save()
            
            AuditLog.objects.create(
                user=request.user,
                action='create_user',
                model_name='User',
                object_id=user.id,
                changes={'username': user.username, 'role': user.role}
            )
            
            messages.success(request, f'Корбар {user.username} бо муваффақият сохта шуд. Паролӣ default: 1234')
            return redirect('users_list')
    else:
        form = UserForm()
    
    return render(request, 'users/user_form.html', {'form': form, 'action': 'create'})


@login_required
def user_edit(request, user_id):
    """Edit user"""
    if request.user.role not in ['director'] and not request.user.is_superuser:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        form = UserForm(request.POST, instance=user)
        if form.is_valid():
            form.save()
            
            AuditLog.objects.create(
                user=request.user,
                action='edit_user',
                model_name='User',
                object_id=user.id
            )
            
            messages.success(request, f'Корбар {user.username} навсозӣ шуд.')
            return redirect('users_list')
    else:
        form = UserForm(instance=user)
    
    return render(request, 'users/user_form.html', {'form': form, 'action': 'edit', 'user': user})


@login_required
def user_delete(request, user_id):
    """Delete user"""
    if request.user.role not in ['director'] and not request.user.is_superuser:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    user = get_object_or_404(User, id=user_id)
    
    if request.method == 'POST':
        username = user.username
        user.delete()
        
        AuditLog.objects.create(
            user=request.user,
            action='delete_user',
            model_name='User',
            changes={'username': username}
        )
        
        messages.success(request, f'Корбар {username} нест карда шуд.')
        return redirect('users_list')
    
    return render(request, 'users/user_delete_confirm.html', {'user': user})


@login_required
def user_reset_password(request, user_id):
    """Reset user password to default (1234)"""
    if request.user.role not in ['director'] and not request.user.is_superuser:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    user = get_object_or_404(User, id=user_id)
    user.set_password('1234')
    user.must_change_password = True
    user.save()
    
    AuditLog.objects.create(
        user=request.user,
        action='reset_password',
        model_name='User',
        object_id=user.id
    )
    
    messages.success(request, f'Паролӣ корбар {user.username} ба 1234 тағйир дода шуд.')
    return redirect('users_list')


# ==================== OBJECTS ====================

@login_required
def objects_list(request):
    """List all objects"""
    if request.user.role == 'worker':
        objects = Object.objects.filter(status='active')
    else:
        objects = Object.objects.all()
    
    # Додани статистика барои ҳар объект
    objects_with_stats = []
    for obj in objects:
        stats = {
            'object': obj,
            'tasks_count': Task.objects.filter(object=obj).count(),
            'pending_tasks': Task.objects.filter(object=obj, status='new').count(),
            'orders_count': Order.objects.filter(object=obj).count(),
            'budget_remaining': obj.planned_budget - obj.actual_budget,
            'budget_percent': (obj.actual_budget / obj.planned_budget * 100) if obj.planned_budget > 0 else 0,
        }
        objects_with_stats.append(stats)
    
    return render(request, 'objects/objects_list.html', {'objects_with_stats': objects_with_stats})


@login_required
def object_create(request):
    """Create new object"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ObjectForm(request.POST)
        if form.is_valid():
            obj = form.save(commit=False)
            obj.created_by = request.user
            obj.save()
            
            AuditLog.objects.create(
                user=request.user,
                action='create_object',
                model_name='Object',
                object_id=obj.id,
                changes={'name': obj.name}
            )
            
            messages.success(request, f'Объект "{obj.name}" сохта шуд.')
            return redirect('objects_list')
    else:
        form = ObjectForm()
    
    return render(request, 'objects/object_form.html', {'form': form, 'action': 'create'})


@login_required
def object_detail(request, object_id):
    """Object details"""
    obj = get_object_or_404(Object, id=object_id)
    
    # Маълумоти алоқаманд
    orders = Order.objects.filter(object=obj).select_related('product', 'created_by')
    expenses = Expense.objects.filter(object=obj).select_related('category', 'created_by')
    tasks = Task.objects.filter(object=obj).select_related('assigned_to', 'assigned_by')
    
    # Статистика
    total_expenses = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    budget_remaining = obj.planned_budget - total_expenses
    budget_percent = (total_expenses / obj.planned_budget * 100) if obj.planned_budget > 0 else 0
    
    context = {
        'object': obj,
        'orders': orders,
        'expenses': expenses,
        'tasks': tasks,
        'total_expenses': total_expenses,
        'budget_remaining': budget_remaining,
        'budget_percent': budget_percent,
        'pending_tasks': tasks.filter(status='new').count(),
        'completed_tasks': tasks.filter(status='completed').count(),
    }
    
    return render(request, 'objects/object_detail.html', context)


@login_required
def object_edit(request, object_id):
    """Edit object"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    obj = get_object_or_404(Object, id=object_id)
    
    if request.method == 'POST':
        form = ObjectForm(request.POST, instance=obj)
        if form.is_valid():
            form.save()
            messages.success(request, f'Объект "{obj.name}" навсозӣ шуд.')
            return redirect('object_detail', object_id=obj.id)
    else:
        form = ObjectForm(instance=obj)
    
    return render(request, 'objects/object_form.html', {'form': form, 'action': 'edit', 'object': obj})


@login_required
def object_delete(request, object_id):
    """Delete object"""
    if request.user.role != 'director':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    obj = get_object_or_404(Object, id=object_id)
    
    if request.method == 'POST':
        obj_name = obj.name
        obj.delete()
        messages.success(request, f'Объект "{obj_name}" нест карда шуд.')
        return redirect('objects_list')
    
    return render(request, 'objects/object_delete_confirm.html', {'object': obj})


# ==================== PRODUCTS ====================

@login_required
def products_list(request):
    """List all products"""
    products = Product.objects.select_related('category').prefetch_related('inventory')
    categories = Category.objects.all()
    
    # Филтр аз рӯи категория
    category_id = request.GET.get('category')
    if category_id:
        products = products.filter(category_id=category_id)
    
    # Ҷустуҷӯ
    search = request.GET.get('search')
    if search:
        products = products.filter(
            Q(name_normalized__icontains=search.lower()) |
            Q(sku__icontains=search)
        )
    
    return render(request, 'products/products_list.html', {
        'products': products,
        'categories': categories
    })


@login_required
def product_create(request):
    """Create new product"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ProductForm(request.POST)
        if form.is_valid():
            product = form.save()
            
            # Сохтани сабти инвентаризатсия
            Inventory.objects.create(product=product, quantity=0)
            
            AuditLog.objects.create(
                user=request.user,
                action='create_product',
                model_name='Product',
                object_id=product.id,
                changes={'name': product.name_original}
            )
            
            messages.success(request, f'Маҳсулот "{product.name_original}" илова шуд.')
            return redirect('products_list')
    else:
        form = ProductForm()
    
    return render(request, 'products/product_form.html', {'form': form, 'action': 'create'})


@login_required
def product_edit(request, product_id):
    """Edit product"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id)
    old_price = product.price
    
    if request.method == 'POST':
        form = ProductForm(request.POST, instance=product)
        if form.is_valid():
            product = form.save()
            
            # Сабти тағйироти нарх
            if product.price != old_price:
                from .models import PriceHistory
                PriceHistory.objects.create(
                    product=product,
                    old_price=old_price,
                    new_price=product.price,
                    changed_by=request.user
                )
            
            messages.success(request, f'Маҳсулот "{product.name_original}" навсозӣ шуд.')
            return redirect('products_list')
    else:
        form = ProductForm(instance=product)
    
    return render(request, 'products/product_form.html', {'form': form, 'action': 'edit', 'product': product})


@login_required
def product_delete(request, product_id):
    """Delete product"""
    if request.user.role != 'director':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    product = get_object_or_404(Product, id=product_id)
    
    if request.method == 'POST':
        product_name = product.name_original
        product.delete()
        messages.success(request, f'Маҳсулот "{product_name}" нест карда шуд.')
        return redirect('products_list')
    
    return render(request, 'products/product_delete_confirm.html', {'product': product})


@login_required
def product_search(request):
    """AJAX product search for autocomplete"""
    query = request.GET.get('q', '')
    products = Product.objects.filter(
        name_normalized__icontains=query.lower()
    )[:10]
    
    results = [{
        'id': p.id,
        'name': p.name_original,
        'price': str(p.price),
        'unit': p.get_unit_display()
    } for p in products]
    
    return JsonResponse(results, safe=False)


# ==================== CATEGORIES ====================

@login_required
def categories_list(request):
    """List all categories"""
    categories = Category.objects.annotate(
        products_count=Count('products')
    )
    return render(request, 'categories/categories_list.html', {'categories': categories})


@login_required
def category_create(request):
    """Create new category"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save()
            messages.success(request, f'Категория "{category.name}" илова шуд.')
            return redirect('categories_list')
    else:
        form = CategoryForm()
    
    return render(request, 'categories/category_form.html', {'form': form})


# ==================== INVENTORY ====================

@login_required
def inventory_list(request):
    """List inventory"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    inventories = Inventory.objects.select_related('product__category').all()
    low_stock = inventories.filter(quantity__lte=F('threshold'))
    
    # Филтр аз рӯи low stock
    show_low_stock = request.GET.get('low_stock')
    if show_low_stock:
        inventories = low_stock
    
    return render(request, 'inventory/inventory_list.html', {
        'inventories': inventories,
        'low_stock': low_stock,
        'low_stock_count': low_stock.count(),
    })


@login_required
def inventory_edit(request, inventory_id):
    """Edit inventory"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    inventory = get_object_or_404(Inventory, id=inventory_id)
    old_quantity = inventory.quantity
    
    if request.method == 'POST':
        form = InventoryForm(request.POST, instance=inventory)
        if form.is_valid():
            inventory = form.save()
            
            # Агар миқдор тағйир ёфта бошад, лог месозем
            if inventory.quantity != old_quantity:
                quantity_change = inventory.quantity - old_quantity
                
                InventoryLog.objects.create(
                    product=inventory.product,
                    type='adjust',
                    quantity=quantity_change,           # Миқдори тағйирёфта (масалан +10 ё -5)
                    balance_before=old_quantity,        # Миқдор пеш аз тағйир
                    balance_after=inventory.quantity,   # Миқдор пас аз тағйир
                    note='Танзими дастӣ дар панели админ',
                    created_by=request.user
                )
            
            messages.success(request, 'Захираи склад бо муваффақият навсозӣ шуд.')
            return redirect('inventory_list')
    else:
        form = InventoryForm(instance=inventory)
    
    return render(request, 'inventory/inventory_form.html', {
        'form': form,
        'inventory': inventory
    })


@login_required
def inventory_add_stock(request):
    """Add stock to inventory"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        product_id = request.POST.get('product_id')
        quantity = Decimal(request.POST.get('quantity', 0))
        note = request.POST.get('note', '')
        
        with transaction.atomic():
            inventory = Inventory.objects.select_for_update().get(product_id=product_id)
            old_quantity = inventory.quantity
            inventory.quantity += quantity
            inventory.save()
            
            # Лог кардани тағйирот
            InventoryLog.objects.create(
                product_id=product_id,
                type='in',
                quantity=quantity,
                balance_before=old_quantity,
                balance_after=inventory.quantity,
                note=note,
                created_by=request.user
            )
        
        messages.success(request, 'Захира илова карда шуд.')
        return redirect('inventory_list')
    
    products = Product.objects.all()
    return render(request, 'inventory/inventory_add_stock.html', {'products': products})


# ==================== ORDERS ====================

@login_required
def orders_list(request):
    """List all orders"""
    if request.user.role == 'shop':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    orders = Order.objects.select_related('object', 'product', 'created_by', 'delivered_by').all()
    
    if request.user.role == 'delivery':
        orders = orders.filter(status='new')
    
    # Филтр
    status = request.GET.get('status')
    if status:
        orders = orders.filter(status=status)
    
    source = request.GET.get('source')
    if source:
        orders = orders.filter(source=source)
    
    return render(request, 'orders/orders_list.html', {'orders': orders})


@login_required
def order_create(request):
    if request.user.role in ['worker', 'branchpartner', 'shop']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')

    if request.method == 'POST':
        form = OrderForm(request.POST)
        if form.is_valid():
            order = form.save(commit=False)
            order.created_by = request.user

            unit_display = order.product.get_unit_display()
            order.title = f"Заказ #{order.product.name_original} - {order.quantity} {order.product.get_unit_display_tj()}"

            # Автоматикӣ ҳисоби total_amount
            order.total_amount = order.product.price * order.quantity

            # Агар аз анбор бошад — миқдорро кам кунем
            if order.source == 'warehouse':
                try:
                    inventory = Inventory.objects.get(product=order.product)
                    if inventory.quantity < order.quantity:
                        messages.error(request, f'Дар анбор фақат {inventory.quantity} {order.product.get_unit_display_tj()} мавҷуд аст!')
                        return render(request, 'orders/order_form.html', {'form': form})
                    
                    inventory.quantity -= order.quantity
                    inventory.save()

                    # Лог илова кунем (ихтиёрӣ)
                    InventoryLog.objects.create(
                        product=order.product,
                        type='out',
                        quantity=order.quantity,
                        balance_before=inventory.quantity + order.quantity,
                        balance_after=inventory.quantity,
                        note=f'Заказ #{order.id if order.pk else "нав"}',
                        created_by=request.user
                    )
                except Inventory.DoesNotExist:
                    messages.error(request, 'Захира барои ин маҳсулот вуҷуд надорад!')
                    return render(request, 'orders/order_form.html', {'form': form})

            # Агар аз магазин бошад — муҳлати token
            elif order.source == 'shop':
                order.shop_token_expires = timezone.now() + timedelta(days=7)

            order.save()

            messages.success(request, f'Заказ #{order.id} бо муваффақият сохта шуд!')
            if order.source == 'shop':
                shop_link = request.build_absolute_uri(order.get_shop_link())
                messages.info(request, f'Ссылка барои магазин: {shop_link}')

            return redirect('orders_list')
        else:
            # Хатогиҳоро нишон медиҳем
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f"{form.fields[field].label}: {error}")
    else:
        form = OrderForm()

    return render(request, 'orders/order_form.html', {'form': form})


@login_required
def order_detail(request, order_id):
    """Order details"""
    order = get_object_or_404(Order.objects.select_related(
        'object', 'product', 'created_by', 'delivered_by'
    ), id=order_id)
    
    return render(request, 'orders/order_detail.html', {'order': order})


# ==================== SHOP ORDER (PUBLIC) ====================

def shop_order(request, token):
    """Shop order page (accessible with token)"""
    order = get_object_or_404(Order, shop_token=token)
    
    # Санҷиши муҳлати token
    if order.shop_token_expires and order.shop_token_expires < timezone.now():
        return render(request, 'shop/shop_order_expired.html')
    
    if request.method == 'POST':
        form = ShopOrderForm(request.POST)
        if form.is_valid():
            order.is_packed = form.cleaned_data['is_packed']
            order.shop_comment = form.cleaned_data.get('comment', '')
            
            if not order.is_packed and not order.shop_comment:
                messages.error(request, 'Агар "Не" интихоб кунед, комментарий ҳатмист.')
            else:
                order.save()
                return render(request, 'shop/shop_order_success.html')
    else:
        form = ShopOrderForm(initial={
            'is_packed': order.is_packed,
            'comment': order.shop_comment
        })
    
    return render(request, 'shop/shop_order.html', {'order': order, 'form': form})


# ==================== DELIVERY ====================

@login_required
def delivery_list(request):
    """Delivery dashboard"""
    if request.user.role != 'delivery':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    orders = Order.objects.filter(status='new').select_related('object', 'product')
    
    return render(request, 'delivery/delivery_list.html', {'orders': orders})


@login_required
def mark_delivered(request, order_id):
    """Mark order as delivered"""
    if request.user.role != 'delivery':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    order = get_object_or_404(Order, id=order_id)
    
    with transaction.atomic():
        order.status = 'delivered'
        order.delivered_by = request.user
        order.delivered_at = timezone.now()
        order.save()
        
        # Агар аз склад бошад, аз инвентаризатсия кам кунем
        if order.source == 'warehouse':
            try:
                inventory = Inventory.objects.select_for_update().get(product=order.product)
                old_quantity = inventory.quantity
                
                if inventory.quantity < order.quantity:
                    messages.warning(request, 'Огоҳӣ: Дар склад миқдори кофӣ нест!')
                
                inventory.quantity -= order.quantity
                inventory.save()
                
                # Лог кардани тағйироти инвентаризатсия
                InventoryLog.objects.create(
                    product=order.product,
                    type='out',
                    quantity=order.quantity,
                    balance_before=old_quantity,
                    balance_after=inventory.quantity,
                    note=f'Заказ #{order.id} расонида шуд',
                    created_by=request.user
                )
            except Inventory.DoesNotExist:
                messages.error(request, 'Хатогӣ: Инвентаризатсия барои ин маҳсулот вуҷуд надорад!')
                return redirect('delivery_list')
    
    messages.success(request, f'Заказ #{order.id} расонида шуд.')
    return redirect('delivery_list')


# ==================== EXPENSES ====================

@login_required
def expenses_list(request):
    """List expenses"""
    user = request.user
    
    if user.role in ['director', 'bugalter']:
        expenses = Expense.objects.all()
    else:
        expenses = Expense.objects.filter(created_by=user)
    
    expenses = expenses.select_related('object', 'category', 'created_by').order_by('-expense_date')
    
    # Филтр
    month = request.GET.get('month')
    if month:
        expenses = expenses.filter(expense_date__month=month)
    
    source = request.GET.get('source')
    if source:
        expenses = expenses.filter(source=source)
    
    # Ҳисоби умумӣ
    total = expenses.aggregate(Sum('amount'))['amount__sum'] or 0
    
    return render(request, 'expenses/expenses_list.html', {
        'expenses': expenses,
        'total': total
    })


@login_required
def expense_create(request):
    """Create new expense"""
    if request.method == 'POST':
        form = ExpenseForm(request.POST, request.FILES)
        if form.is_valid():
            expense = form.save(commit=False)
            expense.created_by = request.user
            expense.save()
            
            messages.success(request, 'Расход сабт карда шуд.')
            return redirect('expenses_list')
    else:
        form = ExpenseForm()
        # Маҳдуд кардани объектҳо ба фаъолҳо
        form.fields['object'].queryset = Object.objects.filter(status='active')
    
    return render(request, 'expenses/expense_form.html', {'form': form})


@login_required
def expense_delete(request, expense_id):
    """Delete expense"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    expense = get_object_or_404(Expense, id=expense_id)
    
    if request.method == 'POST':
        expense.delete()
        messages.success(request, 'Расход нест карда шуд.')
        return redirect('expenses_list')
    
    return render(request, 'expenses/expense_delete_confirm.html', {'expense': expense})


# ==================== TASKS ====================

@login_required
def tasks_list(request):
    """List tasks"""
    user = request.user
    
    if user.role in ['director', 'superworker']:
        tasks = Task.objects.all()
    else:
        tasks = Task.objects.filter(assigned_to=user)
    
    tasks = tasks.select_related('object', 'assigned_to', 'assigned_by').order_by('-created_at')
    
    # Филтр
    status = request.GET.get('status')
    if status:
        tasks = tasks.filter(status=status)
    
    return render(request, 'tasks/tasks_list.html', {'tasks': tasks})


@login_required
def task_create(request):
    """Create new task"""
    if request.user.role not in ['director', 'superworker']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.assigned_by = request.user
            task.save()
            
            # Лог эҷод кардан
            TaskLog.objects.create(
                task=task,
                action='created',
                note=f'Задания гузошта шуд аз тарафи {request.user.username}',
                created_by=request.user
            )
            
            messages.success(request, 'Задания гузошта шуд.')
            return redirect('tasks_list')
    else:
        form = TaskForm()
    
    return render(request, 'tasks/task_form.html', {'form': form})


@login_required
def task_detail(request, task_id):
    """Task details"""
    task = get_object_or_404(Task.objects.select_related(
        'object', 'assigned_to', 'assigned_by'
    ), id=task_id)
    
    logs = task.logs.select_related('created_by').order_by('-created_at')
    
    return render(request, 'tasks/task_detail.html', {
        'task': task,
        'logs': logs
    })


@login_required
def task_complete(request, task_id):
    """Mark task as completed"""
    task = get_object_or_404(Task, id=task_id)
    
    if request.user != task.assigned_to and request.user.role not in ['director', 'superworker']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        note = request.POST.get('note', '')
        
        task.status = 'completed'
        task.completed_at = timezone.now()
        task.save()
        
        # Лог эҷод кардан
        TaskLog.objects.create(
            task=task,
            action='completed',
            note=note or 'Задания иҷро шуд',
            created_by=request.user
        )
        
        messages.success(request, 'Задания иҷро шуд.')
        return redirect('tasks_list')
    
    return render(request, 'tasks/task_complete_confirm.html', {'task': task})


# ==================== DAILY CHECK-IN ====================

@login_required
def daily_checkin(request):
    """Daily check-in form"""
    today = timezone.now().date()
    
    # Гирифтан ё эҷод кардани check-in-и имрӯз
    checkin, created = DailyCheckIn.objects.get_or_create(
        user=request.user,
        date=today,
        defaults={'response_status': 'pending'}
    )
    
    if checkin.response_status != 'pending':
        messages.info(request, 'Шумо аллакай ҷавоб додед.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = DailyCheckInForm(request.POST, instance=checkin)
        if form.is_valid():
            checkin = form.save(commit=False)
            checkin.response_time = timezone.now()
            checkin.save()
            
            messages.success(request, 'Ҷавоби шумо сабт карда шуд.')
            return redirect('dashboard')
    else:
        form = DailyCheckInForm()
    
    return render(request, 'checkin/daily_checkin.html', {
        'form': form,
        'checkin': checkin
    })


@login_required
def checkins_list(request):
    """Check-ins list (Director only)"""
    if request.user.role != 'director':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    today = timezone.now().date()
    start_date = request.GET.get('start_date')
    end_date = request.GET.get('end_date')
    
    if not start_date:
        start_date = today - timedelta(days=30)
    if not end_date:
        end_date = today
    
    checkins = DailyCheckIn.objects.filter(
        date__range=[start_date, end_date]
    ).select_related('user').order_by('-date', 'user__username')
    
    # Гурӯҳбандӣ аз рӯи сана
    from itertools import groupby
    checkins_by_date = {}
    for date, group in groupby(checkins, key=lambda x: x.date):
        checkins_by_date[date] = list(group)
    
    return render(request, 'checkin/checkins_list.html', {
        'checkins_by_date': checkins_by_date,
        'start_date': start_date,
        'end_date': end_date
    })


# ==================== NOTIFICATIONS ====================

@login_required
def notifications_list(request):
    """List all notifications"""
    notifications = Notification.objects.filter(
        user=request.user
    ).order_by('-created_at')
    
    # Марк кардани ҳамаро ҳамчун хондашуда
    unread = notifications.filter(is_read=False)
    
    return render(request, 'notifications/notifications_list.html', {
        'notifications': notifications,
        'unread_count': unread.count()
    })


@login_required
def notification_read(request, notification_id):
    """Mark notification as read"""
    notification = get_object_or_404(Notification, id=notification_id, user=request.user)
    notification.is_read = True
    notification.save()
    
    if notification.link:
        return redirect(notification.link)
    return redirect('notifications_list')


@login_required
def notifications_mark_all_read(request):
    """Mark all notifications as read"""
    Notification.objects.filter(user=request.user, is_read=False).update(is_read=True)
    messages.success(request, 'Ҳамаи уведомленияҳо хонда шуданд.')
    return redirect('notifications_list')


# ==================== REPORTS ====================

@login_required
def reports(request):
    """Reports dashboard"""
    if request.user.role not in ['director', 'bugalter', 'superworker']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    today = timezone.now().date()
    current_month = today.month
    current_year = today.year
    
    # Харҷҳои моҳона
    monthly_expenses = Expense.objects.filter(
        expense_date__month=current_month,
        expense_date__year=current_year
    ).aggregate(Sum('amount'))['amount__sum'] or 0
    
    # Харҷҳо аз рӯи манбаъ
    expenses_by_source = Expense.objects.filter(
        expense_date__month=current_month,
        expense_date__year=current_year
    ).values('source').annotate(total=Sum('amount'))
    
    # Харҷҳо аз рӯи категория
    expenses_by_category = Expense.objects.filter(
        expense_date__month=current_month,
        expense_date__year=current_year
    ).values('category__name').annotate(total=Sum('amount'))
    
    # Объектҳои фаъол
    active_objects = Object.objects.filter(status='active')
    
    # Буҷети объектҳо
    object_budgets = []
    for obj in active_objects:
        remaining = obj.planned_budget - obj.actual_budget
        percent = (obj.actual_budget / obj.planned_budget * 100) if obj.planned_budget > 0 else 0
        
        object_budgets.append({
            'object': obj,
            'planned': obj.planned_budget,
            'actual': obj.actual_budget,
            'remaining': remaining,
            'percent': percent,
            'status': 'danger' if remaining < 0 else ('warning' if percent > 80 else 'success')
        })
    
    context = {
        'monthly_expenses': monthly_expenses,
        'expenses_by_source': expenses_by_source,
        'expenses_by_category': expenses_by_category,
        'object_budgets': object_budgets,
        'current_month': current_month,
        'current_year': current_year,
    }
    
    return render(request, 'reports/reports.html', context)


@login_required
def reports_export(request):
    """Export reports to Excel"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    # Эҷоди workbook
    wb = openpyxl.Workbook()
    
    # Варақи харҷҳо
    ws1 = wb.active
    ws1.title = 'Расходҳо'
    
    headers = ['Таърих', 'Объект', 'Категория', 'Манбаъ', 'Сумма', 'Тавсиф', 'Корбар']
    ws1.append(headers)
    
    for cell in ws1[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
    
    expenses = Expense.objects.select_related('object', 'category', 'created_by').order_by('-expense_date')
    
    for expense in expenses:
        ws1.append([
            expense.expense_date.strftime('%Y-%m-%d'),
            expense.object.name,
            expense.category.name if expense.category else '-',
            expense.get_source_display(),
            float(expense.amount),
            expense.description[:50],
            expense.created_by.username if expense.created_by else '-'
        ])
    
    # Варақи объектҳо
    ws2 = wb.create_sheet('Объектҳо')
    headers = ['Ном', 'Адрес', 'Муштарӣ', 'Статус', 'Буҷети пешбинӣ', 'Буҷети воқеӣ', 'Боқимонда']
    ws2.append(headers)
    
    for cell in ws2[1]:
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color='CCCCCC', end_color='CCCCCC', fill_type='solid')
    
    objects = Object.objects.all()
    for obj in objects:
        ws2.append([
            obj.name,
            obj.address[:50],
            obj.client_company,
            obj.get_status_display(),
            float(obj.planned_budget),
            float(obj.actual_budget),
            float(obj.planned_budget - obj.actual_budget)
        ])
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename=report_{timezone.now().strftime("%Y%m%d")}.xlsx'
    
    wb.save(response)
    return response


@login_required
def kpi_report(request):
    """KPI report for employees"""
    if request.user.role != 'director':
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    users = User.objects.exclude(role='director')
    
    kpi_data = []
    for user in users:
        # Вазифаҳо
        total_tasks = Task.objects.filter(assigned_to=user).count()
        completed_tasks = Task.objects.filter(assigned_to=user, status='completed').count()
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0
        
        # Check-ins
        checkins = DailyCheckIn.objects.filter(
            user=user,
            date__gte=timezone.now().date() - timedelta(days=30)
        )
        total_days = checkins.count()
        missed_days = checkins.filter(response_status='missed').count()
        attendance_rate = ((total_days - missed_days) / total_days * 100) if total_days > 0 else 0
        
        # Харҷҳо
        monthly_expenses = Expense.objects.filter(
            created_by=user,
            expense_date__gte=timezone.now().date() - timedelta(days=30)
        ).aggregate(Sum('amount'))['amount__sum'] or 0
        
        # Расонидаҳо (барои delivery)
        deliveries = 0
        if user.role == 'delivery':
            deliveries = Order.objects.filter(
                delivered_by=user,
                delivered_at__gte=timezone.now() - timedelta(days=30)
            ).count()
        
        kpi_data.append({
            'user': user,
            'total_tasks': total_tasks,
            'completed_tasks': completed_tasks,
            'completion_rate': round(completion_rate, 1),
            'total_days': total_days,
            'missed_days': missed_days,
            'attendance_rate': round(attendance_rate, 1),
            'monthly_expenses': monthly_expenses,
            'deliveries': deliveries,
        })
    
    return render(request, 'reports/kpi_report.html', {'kpi_data': kpi_data})


# ==================== ARCHIVE ====================

@login_required
def archive(request):
    """Archive of completed objects"""
    if request.user.role not in ['director', 'bugalter']:
        messages.error(request, 'Дастрасӣ рад карда шуд.')
        return redirect('dashboard')
    
    archived_objects = Object.objects.filter(status='completed').order_by('-end_date')
    
    # Додани статистика
    objects_with_stats = []
    for obj in archived_objects:
        total_expenses = Expense.objects.filter(object=obj).aggregate(
            Sum('amount')
        )['amount__sum'] or 0
        
        objects_with_stats.append({
            'object': obj,
            'total_expenses': total_expenses,
            'budget_diff': obj.planned_budget - total_expenses,
            'tasks_count': Task.objects.filter(object=obj).count(),
            'orders_count': Order.objects.filter(object=obj).count(),
        })
    
    return render(request, 'archive/archive.html', {
        'objects_with_stats': objects_with_stats
    })


# ==================== PROFILE ====================

@login_required
def profile(request):
    """User profile"""
    user = request.user
    today = timezone.now().date()
    
    context = {'user': user}
    
    if user.role in ['worker', 'superworker', 'branchpartner']:
        my_tasks = Task.objects.filter(assigned_to=user)
        
        context.update({
            'total_tasks': my_tasks.count(),
            'completed_tasks': my_tasks.filter(status='completed').count(),
            'pending_tasks': my_tasks.filter(status='new').count(),
            
            'monthly_expenses': Expense.objects.filter(
                created_by=user,
                expense_date__month=today.month,
                expense_date__year=today.year
            ).aggregate(total=Sum('amount'))['total'] or 0,
            
            'recent_tasks': my_tasks.order_by('-created_at')[:5],
            'recent_expenses': Expense.objects.filter(
                created_by=user
            ).order_by('-expense_date')[:5],
        })
        
    elif user.role == 'delivery':
        deliveries = Order.objects.filter(delivered_by=user)
        
        context.update({
            'total_deliveries': deliveries.count(),
            'monthly_deliveries': deliveries.filter(
                delivered_at__month=today.month,
                delivered_at__year=today.year
            ).count(),
            'recent_deliveries': deliveries.order_by('-delivered_at')[:10],
        })
    
    return render(request, 'profile/profile.html', context)

from django.http import JsonResponse
from django.views.decorators.http import require_http_methods

@require_http_methods(["GET"])
@login_required
def inventory_api(request, product_id):
    """API барои миқдори анбор"""
    try:
        inventory = Inventory.objects.get(product_id=product_id)
        return JsonResponse({
            'quantity': float(inventory.quantity),
            'threshold': float(inventory.threshold),
            'is_available': inventory.quantity > 0
        })
    except Inventory.DoesNotExist:
        return JsonResponse({
            'quantity': 0.0,
            'threshold': 10.0,
            'is_available': False
        })