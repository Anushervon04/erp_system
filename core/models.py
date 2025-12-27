from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager
from django.core.validators import MinValueValidator
from django.utils import timezone
from decimal import Decimal
import uuid


class UserManager(BaseUserManager):
    def create_user(self, username, password=None, **extra_fields):
        if not username:
            raise ValueError('Username is required')
        user = self.model(username=username, **extra_fields)
        user.set_password(password or '1234')
        user.save(using=self._db)
        return user

    def create_superuser(self, username, password=None, **extra_fields):
        extra_fields.setdefault('role', 'director')
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(username, password, **extra_fields)


class User(AbstractUser):
    ROLE_CHOICES = [
        ('director', 'Директор'),
        ('bugalter', 'Бугалтер'),
        ('superworker', 'Супервоҳк'),
        ('worker', 'Коргар'),
        ('delivery', 'Расонанда'),
        ('shop', 'Магазин'),
        ('branchpartner', 'Шарики филиал'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='worker')
    phone = models.CharField(max_length=20, blank=True, null=True)
    must_change_password = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    objects = UserManager()
    
    class Meta:
        db_table = 'users'
        ordering = ['username']
    
    def __str__(self):
        return f"{self.username} ({self.get_role_display()})"


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=255)
    model_name = models.CharField(max_length=100)
    object_id = models.IntegerField(null=True, blank=True)
    changes = models.JSONField(default=dict)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'audit_logs'
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=['-created_at']),
            models.Index(fields=['user', '-created_at']),
        ]


class Object(models.Model):
    STATUS_CHOICES = [
        ('active', 'Дар кор'),
        ('completed', 'Тамом шуд'),
    ]
    
    name = models.CharField(max_length=255)
    address = models.TextField()
    client_company = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='active')
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    planned_budget = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    actual_budget = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_objects')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'objects'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.name


class Category(models.Model):
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'categories'
        verbose_name_plural = 'Categories'
    
    def __str__(self):
        return self.name


class Product(models.Model):
    UNIT_CHOICES = [
        ('pcs', 'дона'),
        ('m', 'метр'),
        ('m2', 'метри квадратӣ'),
        ('kg', 'кг'),
        ('l', 'литр'),
        ('box', 'қуттӣ'),
        ('set', 'комплект'),
    ]
    
    name_original = models.CharField(max_length=255)
    name_normalized = models.CharField(max_length=255, unique=True, db_index=True)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='products')
    unit = models.CharField(max_length=10, choices=UNIT_CHOICES, default='pcs')
    sku = models.CharField(max_length=100, unique=True, blank=True, null=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'products'
        ordering = ['name_normalized']
    
    def save(self, *args, **kwargs):
        self.name_normalized = self.name_original.lower().strip()
        super().save(*args, **kwargs)
    
    def __str__(self):
        return self.name_original


class PriceHistory(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='price_history')
    old_price = models.DecimalField(max_digits=12, decimal_places=2)
    new_price = models.DecimalField(max_digits=12, decimal_places=2)
    changed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    changed_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'price_history'
        ordering = ['-changed_at']


class Inventory(models.Model):
    product = models.OneToOneField(Product, on_delete=models.CASCADE, related_name='inventory')
    quantity = models.DecimalField(max_digits=12, decimal_places=2, default=0, validators=[MinValueValidator(0)])
    threshold = models.DecimalField(max_digits=12, decimal_places=2, default=10, validators=[MinValueValidator(0)])
    last_updated = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'inventory'
        verbose_name_plural = 'Inventories'
    
    def __str__(self):
        return f"{self.product.name_original}: {self.quantity}"
    
    def is_low_stock(self):
        return self.quantity <= self.threshold


class InventoryLog(models.Model):
    TYPE_CHOICES = [
        ('in', 'Воридот'),
        ('out', 'Баромад'),
        ('adjust', 'Танзим'),
    ]
    
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='inventory_logs')
    type = models.CharField(max_length=10, choices=TYPE_CHOICES)
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    balance_before = models.DecimalField(max_digits=12, decimal_places=2)
    balance_after = models.DecimalField(max_digits=12, decimal_places=2)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'inventory_logs'
        ordering = ['-created_at']


class Order(models.Model):
    SOURCE_CHOICES = [
        ('warehouse', 'Склад'),
        ('shop', 'Магазин'),
    ]
    
    STATUS_CHOICES = [
        ('new', 'Нав'),
        ('delivered', 'Расонида шуд'),
    ]
    
    object = models.ForeignKey(Object, on_delete=models.CASCADE, related_name='orders')
    title = models.CharField(max_length=255)
    product = models.ForeignKey(Product, on_delete=models.SET_NULL, null=True, related_name='orders')
    quantity = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0.01)])
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    shop_token = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    shop_token_expires = models.DateTimeField(null=True, blank=True)
    is_packed = models.BooleanField(default=False)
    shop_comment = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_orders')
    delivered_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, related_name='delivered_orders')
    delivered_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'orders'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Заказ #{self.id} - {self.title}"
    
    def get_shop_link(self):
        from django.conf import settings
        base_url = settings.ALLOWED_HOSTS[0] if settings.ALLOWED_HOSTS else 'localhost:8000'
        return f"http://{base_url}/shop/{self.shop_token}/"


class Expense(models.Model):
    SOURCE_CHOICES = [
        ('warehouse', 'Склад'),
        ('shop', 'Магазин'),
        ('service', 'Хизмат'),
    ]
    
    object = models.ForeignKey(Object, on_delete=models.CASCADE, related_name='expenses')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, related_name='expenses')
    source = models.CharField(max_length=20, choices=SOURCE_CHOICES)
    amount = models.DecimalField(max_digits=12, decimal_places=2, validators=[MinValueValidator(0)])
    description = models.TextField()
    receipt_image = models.ImageField(upload_to='receipts/%Y/%m/', null=True, blank=True)
    expense_date = models.DateField(default=timezone.now)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='expenses')
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'expenses'
        ordering = ['-expense_date', '-created_at']
    
    def __str__(self):
        return f"{self.get_source_display()} - {self.amount}"


class Task(models.Model):
    STATUS_CHOICES = [
        ('new', 'Нав'),
        ('completed', 'Иҷрошуда'),
    ]
    
    object = models.ForeignKey(Object, on_delete=models.CASCADE, related_name='tasks')
    title = models.CharField(max_length=255)
    description = models.TextField()
    assigned_to = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='assigned_tasks')
    assigned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, related_name='created_tasks')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='new')
    deadline = models.DateTimeField(null=True, blank=True)
    completed_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        db_table = 'tasks'
        ordering = ['-created_at']
    
    def __str__(self):
        return self.title


class TaskLog(models.Model):
    task = models.ForeignKey(Task, on_delete=models.CASCADE, related_name='logs')
    action = models.CharField(max_length=100)
    note = models.TextField(blank=True)
    created_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'task_logs'
        ordering = ['-created_at']


class DailyCheckIn(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='checkins')
    date = models.DateField()
    response_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Интизор'),
            ('yes', 'Ҳа'),
            ('no', 'Не'),
            ('missed', 'Ҷавоб надод'),
        ],
        default='pending'
    )
    response_time = models.DateTimeField(null=True, blank=True)
    comment = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'daily_checkins'
        unique_together = ['user', 'date']
        ordering = ['-date', 'user']
    
    def __str__(self):
        return f"{self.user.username} - {self.date}"


class Notification(models.Model):
    TYPE_CHOICES = [
        ('checkin', 'Daily Check-in'),
        ('inventory', 'Склад'),
        ('order', 'Заказ'),
        ('task', 'Задания'),
        ('system', 'Система'),
    ]
    
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    type = models.CharField(max_length=20, choices=TYPE_CHOICES)
    title = models.CharField(max_length=255)
    message = models.TextField()
    link = models.CharField(max_length=255, blank=True)
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        db_table = 'notifications'
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.user.username}"
