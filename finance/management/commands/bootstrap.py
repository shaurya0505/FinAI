import os
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.core.management import call_command


class Command(BaseCommand):
    """
    Idempotent setup command for deployment environments without shell access
    (e.g. Render free tier). Safe to run on every build/deploy.

    Reads credentials from environment variables:
      DJANGO_SUPERUSER_USERNAME
      DJANGO_SUPERUSER_EMAIL
      DJANGO_SUPERUSER_PASSWORD

    Creates the superuser if it doesn't exist yet, resets the password if it
    does, and seeds demo data if that user has no transactions yet.
    """
    help = "Create/update the default superuser and seed demo data, safely re-runnable."

    def handle(self, *args, **options):
        username = os.environ.get("DJANGO_SUPERUSER_USERNAME")
        email = os.environ.get("DJANGO_SUPERUSER_EMAIL", "")
        password = os.environ.get("DJANGO_SUPERUSER_PASSWORD")

        if not username or not password:
            self.stdout.write(self.style.WARNING(
                "DJANGO_SUPERUSER_USERNAME / DJANGO_SUPERUSER_PASSWORD not set. Skipping bootstrap."
            ))
            return

        user, created = User.objects.get_or_create(
            username=username,
            defaults={"email": email, "is_staff": True, "is_superuser": True},
        )
        user.set_password(password)  # always sync password to the env var value
        user.is_staff = True
        user.is_superuser = True
        user.email = email or user.email
        user.save()

        if created:
            self.stdout.write(self.style.SUCCESS(f"Created superuser '{username}'."))
        else:
            self.stdout.write(self.style.SUCCESS(f"Superuser '{username}' already existed; password synced."))

        # Seed demo data only if this user has no transactions yet, so re-deploys don't duplicate data.
        if not user.transactions.exists():
            call_command("seed_demo_data", username=username, months=3)
            self.stdout.write(self.style.SUCCESS("Seeded demo data."))
        else:
            self.stdout.write("Transactions already exist for this user; skipping seed.")