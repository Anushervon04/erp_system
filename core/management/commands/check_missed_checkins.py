from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import User, DailyCheckIn, Notification


class Command(BaseCommand):
    help = 'Mark missed check-ins and alert director at 10:00'

    def handle(self, *args, **kwargs):
        today = timezone.now().date()
        
        # Get pending check-ins
        pending_checkins = DailyCheckIn.objects.filter(
            date=today,
            response_status='pending'
        ).select_related('user')
        
        missed_count = 0
        director = User.objects.filter(role='director').first()
        
        for checkin in pending_checkins:
            checkin.response_status = 'missed'
            checkin.save()
            missed_count += 1
            
            # Alert director
            if director:
                Notification.objects.create(
                    user=director,
                    type='checkin',
                    title='Огоҳӣ: Ҷавоб надод',
                    message=f'{checkin.user.username} дар {today} ҷавоб надод',
                    link='/checkins/'
                )
        
        self.stdout.write(
            self.style.WARNING(
                f'Marked {missed_count} check-ins as missed for {today}'
            )
        )
