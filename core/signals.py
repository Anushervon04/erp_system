from django.db import models
from django.db.models.signals import post_save, pre_save
from django.dispatch import receiver
from .models import (
    Order, Task, Inventory, DailyCheckIn, 
    Notification, Expense, Object, User, AuditLog
)
from django.utils import timezone
from datetime import timedelta
from django.db.models import Sum


@receiver(post_save, sender=Order)
def order_notification(sender, instance, created, **kwargs):
    """Send notification when new order is created"""
    if created:
        # Notify delivery users
        delivery_users = User.objects.filter(role='delivery')
        for user in delivery_users:
            Notification.objects.create(
                user=user,
                type='order',
                title='Закази нав',
                message=f'Закази нав #{instance.id}: {instance.title}',
                link=f'/orders/{instance.id}/'
            )


@receiver(post_save, sender=Task)
def task_notification(sender, instance, created, **kwargs):
    """Send notification when task is assigned"""
    if created and instance.assigned_to:
        Notification.objects.create(
            user=instance.assigned_to,
            type='task',
            title='Заданияи нав',
            message=f'Шумо заданияи нав гирифтед: {instance.title}',
            link=f'/tasks/{instance.id}/'
        )


@receiver(post_save, sender=Inventory)
def inventory_low_stock_notification(sender, instance, **kwargs):
    """Send notification when inventory is low"""
    if instance.is_low_stock():
        director = User.objects.filter(role='director').first()
        if director:
            Notification.objects.create(
                user=director,
                type='inventory',
                title='Огоҳӣ: Захираи кам',
                message=f'Маҳсулот "{instance.product.name_original}" дар склад кам шуд. Боқимонда: {instance.quantity}',
                link='/inventory/'
            )


@receiver(post_save, sender=DailyCheckIn)
def checkin_alert(sender, instance, created, **kwargs):
    """Send alert to director if check-in is missed"""
    if instance.response_status == 'missed':
        director = User.objects.filter(role='director').first()
        if director:
            Notification.objects.create(
                user=director,
                type='checkin',
                title='Огоҳӣ: Ҷавоб надод',
                message=f'{instance.user.username} дар {instance.date} ҷавоб надод',
                link='/checkins/'
            )


@receiver(post_save, sender=Expense)
def update_object_budget(sender, instance, created, **kwargs):
    """Update object actual budget when expense is created"""
    if created:
        obj = instance.object
        total_expenses = Expense.objects.filter(object=obj).aggregate(
            total=Sum('amount')
        )['total'] or 0
        obj.actual_budget = total_expenses
        obj.save(update_fields=['actual_budget'])
