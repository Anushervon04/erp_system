from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import User, DailyCheckIn, Notification


class Command(BaseCommand):
    help = 'Create daily check-in records at 08:30'

    def handle(self, *args, **kwargs):
        today = timezone.now().date()
        
        # Get all active users (exclude shop role)
        users = User.objects.exclude(role='shop').filter(is_active=True)
        
        created_count = 0
        for user in users:
            checkin, created = DailyCheckIn.objects.get_or_create(
                user=user,
                date=today,
                defaults={'response_status': 'pending'}
            )
            
            if created:
                created_count += 1
                
                # Create notification
                Notification.objects.create(
                    user=user,
                    type='checkin',
                    title='Daily Check-in',
                    message='ЛутфанDaily Check-in-ро пур кунед',
                    link='/checkin/'
                )
        
        self.stdout.write(
            self.style.SUCCESS(
                f'Successfully created {created_count} check-in records for {today}'
            )
        )
