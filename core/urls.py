from django.urls import path
from . import views

urlpatterns = [
    # Authentication
    path('', views.login_view),             # ← Бе name
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('change-password/', views.change_password, name='change_password'),
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Users Management (Director/Superuser only)
    path('users/', views.users_list, name='users_list'),
    path('users/create/', views.user_create, name='user_create'),
    path('users/<int:user_id>/edit/', views.user_edit, name='user_edit'),
    path('users/<int:user_id>/delete/', views.user_delete, name='user_delete'),
    path('users/<int:user_id>/reset-password/', views.user_reset_password, name='user_reset_password'),
    
    # Objects
    path('objects/', views.objects_list, name='objects_list'),
    path('objects/create/', views.object_create, name='object_create'),
    path('objects/<int:object_id>/', views.object_detail, name='object_detail'),
    path('objects/<int:object_id>/edit/', views.object_edit, name='object_edit'),
    path('objects/<int:object_id>/delete/', views.object_delete, name='object_delete'),
    
    # Products
    path('products/', views.products_list, name='products_list'),
    path('products/create/', views.product_create, name='product_create'),
    path('products/<int:product_id>/edit/', views.product_edit, name='product_edit'),
    path('products/<int:product_id>/delete/', views.product_delete, name='product_delete'),
    path('products/search/', views.product_search, name='product_search'),
    
    # Categories
    path('categories/', views.categories_list, name='categories_list'),
    path('categories/create/', views.category_create, name='category_create'),
    
    # Inventory
    path('inventory/', views.inventory_list, name='inventory_list'),
    path('inventory/<int:inventory_id>/edit/', views.inventory_edit, name='inventory_edit'),
    path('inventory/add-stock/', views.inventory_add_stock, name='inventory_add_stock'),
    
    # Orders
    path('orders/', views.orders_list, name='orders_list'),
    path('orders/create/', views.order_create, name='order_create'),
    path('orders/<int:order_id>/', views.order_detail, name='order_detail'),
    
    # Shop Order (Public with token)
    path('shop/<uuid:token>/', views.shop_order, name='shop_order'),
    
    # Delivery
    path('delivery/', views.delivery_list, name='delivery_list'),
    path('delivery/<int:order_id>/mark-delivered/', views.mark_delivered, name='mark_delivered'),
    
    # Expenses
    path('expenses/', views.expenses_list, name='expenses_list'),
    path('expenses/create/', views.expense_create, name='expense_create'),
    path('expenses/<int:expense_id>/delete/', views.expense_delete, name='expense_delete'),

    path('api/inventory/<int:product_id>/', views.inventory_api, name='inventory_api'),

    # Tasks
    path('tasks/', views.tasks_list, name='tasks_list'),
    path('tasks/create/', views.task_create, name='task_create'),
    path('tasks/<int:task_id>/', views.task_detail, name='task_detail'),
    path('tasks/<int:task_id>/complete/', views.task_complete, name='task_complete'),
    # path('api/inventory/<int:product_id>/', views.inventory_api, name='inventory_api'),
    # Daily Check-in
    path('checkin/', views.daily_checkin, name='daily_checkin'),
    path('checkins/', views.checkins_list, name='checkins_list'),
    
    # Notifications
    path('notifications/', views.notifications_list, name='notifications_list'),
    path('notifications/<int:notification_id>/read/', views.notification_read, name='notification_read'),
    path('notifications/mark-all-read/', views.notifications_mark_all_read, name='notifications_mark_all_read'),
    
    # Reports
    path('reports/', views.reports, name='reports'),
    path('reports/export/', views.reports_export, name='reports_export'),
    path('reports/kpi/', views.kpi_report, name='kpi_report'),
    
    # Archive
    path('archive/', views.archive, name='archive'),
    
    # Profile
    path('profile/', views.profile, name='profile'),
]
