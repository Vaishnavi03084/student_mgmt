# student_app/management/commands/setup_profiles.py
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from student_app.models import UserProfile

class Command(BaseCommand):
    help = 'Create user profiles for existing users'

    def handle(self, *args, **kwargs):
        users = User.objects.all()
        for user in users:
            profile, created = UserProfile.objects.get_or_create(user=user)
            if created:
                profile.role = 'admin' if user.is_superuser else 'staff'
                profile.save()
                self.stdout.write(
                    self.style.SUCCESS(f'Created profile for {user.username} with role {profile.role}')
                )