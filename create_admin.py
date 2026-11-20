"""
Script to create or update the admin (superuser) account.
Run: python create_admin.py

Admin credentials must be supplied through environment variables.
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'job.settings')
django.setup()

from account.models import User

ADMIN_EMAIL = os.environ.get('ADMIN_EMAIL')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD')
ADMIN_FIRST = os.environ.get('ADMIN_FIRST', 'Admin')
ADMIN_LAST = os.environ.get('ADMIN_LAST', 'User')
if not ADMIN_EMAIL or not ADMIN_PASSWORD:
    raise RuntimeError('Set ADMIN_EMAIL and ADMIN_PASSWORD before running this script.')

user, created = User.objects.get_or_create(
    email=ADMIN_EMAIL,
    defaults={
        'first_name': ADMIN_FIRST,
        'last_name':  ADMIN_LAST,
        'is_staff':   True,
        'is_superuser': True,
        'is_active':  True,
    }
)

if created:
    user.set_password(ADMIN_PASSWORD)
    user.save()
    print(f'✅ Admin created: {ADMIN_EMAIL}')
else:
    # Update credentials on every run to keep them in sync
    user.first_name  = ADMIN_FIRST
    user.last_name   = ADMIN_LAST
    user.is_staff    = True
    user.is_superuser = True
    user.is_active   = True
    user.set_password(ADMIN_PASSWORD)
    user.save()
    print(f'✅ Admin updated: {ADMIN_EMAIL}')
