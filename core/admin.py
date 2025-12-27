from django.contrib import admin
from .models import (
    User, AuditLog, Object, Category, Product, PriceHistory,
    Inventory, InventoryLog, Order, Expense, Task, TaskLog,
    DailyCheckIn, Notification
)

@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'role', 'first_name', 'last_name', 'email', 'phone', 'must_change_password', 'created_at')
    list_filter = ('role', 'must_change_password', 'created_at')
    search_fields = ('username', 'first_name', 'last_name', 'email', 'phone')
    readonly_fields = ('created_at', 'updated_at')
    fieldsets = (
        ('Маълумоти асосӣ', {
            'fields': ('username', 'password', 'first_name', 'last_name', 'email', 'phone')
        }),
        ('Дастрасӣ', {
            'fields': ('role', 'must_change_password', 'is_staff', 'is_superuser', 'is_active')
        }),
        ('Таърих', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )

@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'model_name', 'object_id', 'ip_address', 'created_at')
    list_filter = ('action', 'model_name', 'created_at')
    search_fields = ('user__username', 'ip_address', 'action')
    readonly_fields = ('user', 'action', 'model_name', 'object_id', 'changes', 'ip_address', 'created_at')
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

@admin.register(Object)
class ObjectAdmin(admin.ModelAdmin):
    list_display = ('name', 'address_short', 'client_company', 'status', 'planned_budget', 'actual_budget', 'budget_diff', 'start_date', 'end_date')
    list_filter = ('status', 'start_date', 'end_date')
    search_fields = ('name', 'address', 'client_company')
    readonly_fields = ('actual_budget', 'created_by', 'created_at', 'updated_at')
    date_hierarchy = 'start_date'
    
    def address_short(self, obj):
        return obj.address[:50] + '...' if len(obj.address) > 50 else obj.address
    address_short.short_description = 'Адрес'
    
    def budget_diff(self, obj):
        diff = obj.planned_budget - obj.actual_budget
        color = 'green' if diff >= 0 else 'red'
        return f'<span style="color: {color};">{diff:,.2f}</span>'
    budget_diff.short_description = 'Боқимонда'
    budget_diff.allow_tags = True

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'products_count', 'created_at')
    search_fields = ('name', 'description')
    readonly_fields = ('created_at',)
    
    def products_count(self, obj):
        return obj.products.count()
    products_count.short_description = 'Миқдори маҳсулот'

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ('name_original', 'category', 'unit', 'price', 'sku', 'current_stock', 'created_at')
    list_filter = ('category', 'unit', 'created_at')
    search_fields = ('name_original', 'name_normalized', 'sku')
    readonly_fields = ('name_normalized', 'created_at', 'updated_at')
    
    def current_stock(self, obj):
        try:
            return obj.inventory.quantity
        except:
            return '-'
    current_stock.short_description = 'Дар склад'

@admin.register(PriceHistory)
class PriceHistoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'old_price', 'new_price', 'price_change', 'changed_by', 'changed_at')
    list_filter = ('changed_at', 'product')
    search_fields = ('product__name_original',)
    readonly_fields = ('product', 'old_price', 'new_price', 'changed_by', 'changed_at')
    date_hierarchy = 'changed_at'
    
    def price_change(self, obj):
        diff = obj.new_price - obj.old_price
        percent = (diff / obj.old_price * 100) if obj.old_price else 0
        color = 'green' if diff >= 0 else 'red'
        return f'<span style="color: {color};">{diff:+.2f} ({percent:+.1f}%)</span>'
    price_change.short_description = 'Тағйирот'
    price_change.allow_tags = True

@admin.register(Inventory)
class InventoryAdmin(admin.ModelAdmin):
    list_display = ('product', 'quantity', 'threshold', 'stock_status', 'last_updated')
    list_filter = ('last_updated',)
    search_fields = ('product__name_original',)
    readonly_fields = ('last_updated',)
    
    def stock_status(self, obj):
        if obj.is_low_stock():
            return '<span style="color: red; font-weight: bold;">⚠ КАМ</span>'
        return '<span style="color: green;">✓ Хуб</span>'
    stock_status.short_description = 'Ҳолат'
    stock_status.allow_tags = True

@admin.register(InventoryLog)
class InventoryLogAdmin(admin.ModelAdmin):
    list_display = ('id', 'product', 'type', 'quantity', 'balance_before', 'balance_after', 'created_by', 'created_at')
    list_filter = ('type', 'created_at', 'product')
    search_fields = ('product__name_original', 'note', 'created_by__username')
    readonly_fields = ('product', 'type', 'quantity', 'balance_before', 'balance_after', 'note', 'created_by', 'created_at')
    date_hierarchy = 'created_at'
    
    def has_add_permission(self, request):
        return False
    
    def has_change_permission(self, request, obj=None):
        return False

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'object', 'product', 'quantity', 'source', 'status', 'is_packed', 'created_by', 'created_at')
    list_filter = ('status', 'source', 'is_packed', 'created_at')
    search_fields = ('title', 'object__name', 'product__name_original', 'shop_comment')
    readonly_fields = ('shop_token', 'shop_token_expires', 'delivered_by', 'delivered_at', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'

@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('id', 'object', 'category', 'amount', 'source', 'expense_date', 'created_by', 'created_at')
    list_filter = ('source', 'expense_date', 'category')
    search_fields = ('description', 'created_by__username', 'object__name')
    readonly_fields = ('created_by', 'created_at')
    date_hierarchy = 'expense_date'

@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ('id', 'title', 'object', 'assigned_to', 'assigned_by', 'status', 'deadline', 'completed_at', 'created_at')
    list_filter = ('status', 'created_at', 'deadline')
    search_fields = ('title', 'description', 'assigned_to__username')
    readonly_fields = ('assigned_by', 'completed_at', 'created_at', 'updated_at')
    date_hierarchy = 'created_at'

@admin.register(TaskLog)
class TaskLogAdmin(admin.ModelAdmin):
    list_display = ('task', 'action', 'note_short', 'created_by', 'created_at')
    list_filter = ('action', 'created_at')
    search_fields = ('task__title', 'note', 'created_by__username')
    readonly_fields = ('task', 'action', 'note', 'created_by', 'created_at')
    date_hierarchy = 'created_at'
    
    def note_short(self, obj):
        return obj.note[:50] + '...' if len(obj.note) > 50 else obj.note
    note_short.short_description = 'Эзоҳ'

@admin.register(DailyCheckIn)
class DailyCheckInAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'response_status', 'response_time', 'comment_short', 'created_at')
    list_filter = ('response_status', 'date')
    search_fields = ('user__username', 'comment')
    readonly_fields = ('created_at',)
    date_hierarchy = 'date'
    
    def comment_short(self, obj):
        return obj.comment[:30] + '...' if len(obj.comment) > 30 else obj.comment
    comment_short.short_description = 'Комментарий'

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'type', 'title', 'is_read', 'created_at')
    list_filter = ('type', 'is_read', 'created_at')
    search_fields = ('title', 'message', 'user__username')
    readonly_fields = ('created_at',)
    date_hierarchy = 'created_at'