from django.shortcuts import redirect
from django.urls import reverse
from django.contrib import messages


class RoleBasedAccessMiddleware:
    """Middleware for RBAC (Role-Based Access Control)"""

    def __init__(self, get_response):
        self.get_response = get_response

        # Public URLs (does NOT require auth)
        self.public_urls = [
            'login',
            'logout',
            'shop_order',
            'static',
            'media',
        ]

        # URLs that don't require password change
        self.password_change_exempt = [
            'logout',
            'change_password',
            'static',
            'media',
        ]

        # Role-based permissions
        self.role_permissions = {
            'director': ['*'],  # Full access

            'bugalter': [
                'dashboard', 'expenses_list', 'expense_create', 'expense_delete',
                'reports', 'reports_export', 'kpi_report', 'archive', 
                'objects_list', 'object_create', 'object_detail', 'object_edit',
                'products_list', 'product_create', 'product_edit', 'product_search',
                'categories_list', 'category_create',
                'inventory_list', 'inventory_edit', 'inventory_add_stock',
                'orders_list', 'order_create', 'order_detail',
                'notifications_list', 'notification_read', 'notifications_mark_all_read',
                'profile', 'change_password',
            ],

            'superworker': [
                'dashboard', 'tasks_list', 'task_create', 'task_detail', 'task_complete',
                'expenses_list', 'expense_create', 'reports', 
                'objects_list', 'object_detail',
                'notifications_list', 'notification_read', 'notifications_mark_all_read',
                'daily_checkin', 'profile', 'change_password',
            ],

            'worker': [
                'dashboard', 'tasks_list', 'task_detail', 'task_complete',
                'expenses_list', 'expense_create', 'reports',
                'objects_list', 'object_detail',
                'notifications_list', 'notification_read', 'notifications_mark_all_read',
                'daily_checkin', 'profile', 'change_password',
            ],

            'delivery': [
                'dashboard', 'orders_list', 'order_detail', 
                'delivery_list', 'mark_delivered',
                'expenses_list', 'expense_create',
                'notifications_list', 'notification_read', 'notifications_mark_all_read',
                'daily_checkin', 'profile', 'change_password',
            ],

            'shop': [
                'dashboard', 'shop_order',
                'profile', 'change_password',
            ],

            'branchpartner': [
                'dashboard', 'tasks_list', 'task_detail', 'task_complete',
                'expenses_list', 'expense_create',
                'objects_list', 'object_detail',
                'notifications_list', 'notification_read', 'notifications_mark_all_read',
                'daily_checkin', 'profile', 'change_password',
            ],
        }

    def __call__(self, request):
        return self.get_response(request)

    def process_view(self, request, view_func, view_args, view_kwargs):

        path = request.path.strip('/')
        url_name = request.resolver_match.url_name if request.resolver_match else None

        # 1. Public URLs → always allowed
        if any(pub in path for pub in self.public_urls):
            return None

        # 2. Require login
        if not request.user.is_authenticated:
            return redirect('login')

        # 3. Force change password (fixes redirect loop!)
        if request.user.must_change_password:
            if url_name not in self.password_change_exempt:
                messages.warning(request, 'Лутфан аввал паролро иваз кунед.')
                return redirect('change_password')
            return None 

        # 4. Superusers have full access
        if request.user.is_superuser:
            return None

        # 5. Directors have full access
        user_role = request.user.role
        if user_role == 'director':
            return None

        # 6. Get allowed permissions
        allowed = self.role_permissions.get(user_role, [])

        # 7. Allow access only if URL is in allowed list
        if '*' not in allowed and url_name not in allowed:
            messages.error(request, "Шумо ба ин саҳифа дастрасӣ надоред.")
            return redirect('dashboard')

        return None