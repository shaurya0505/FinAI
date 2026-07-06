import random
from datetime import date
from dateutil.relativedelta import relativedelta

from django.core.management.base import BaseCommand
from django.contrib.auth.models import User

from finance.models import Category, Transaction, Budget
from finance.categorization import categorize

# Realistic sample descriptions per rough category, so auto-categorization
# has something genuine to chew on -- these aren't hand-assigned categories,
# they get run through categorize() just like a real user's entries would.
SAMPLE_DESCRIPTIONS = [
    ("Swiggy dinner order", 350, 700),
    ("Zomato lunch order", 200, 500),
    ("Uber ride to college", 80, 250),
    ("Ola ride home", 100, 300),
    ("Petrol refill", 500, 1200),
    ("Amazon order - electronics", 500, 3000),
    ("Flipkart order - accessories", 300, 2000),
    ("Myntra clothing purchase", 400, 2500),
    ("Electricity bill payment", 800, 1800),
    ("Wifi broadband recharge", 600, 900),
    ("Netflix subscription", 199, 649),
    ("Spotify subscription", 119, 119),
    ("BigBasket grocery order", 600, 1800),
    ("Blinkit quick grocery", 150, 600),
    ("Apollo Pharmacy purchase", 100, 900),
    ("Rent payment", 8000, 8000),
]

INCOME_DESCRIPTIONS = [
    ("Monthly stipend", 5000, 8000),
    ("Freelance project payment", 2000, 6000),
]


class Command(BaseCommand):
    help = "Seed realistic demo transactions, categories, and budgets for a given user."

    def add_arguments(self, parser):
        parser.add_argument(
            "--username", type=str, default=None,
            help="Username to seed data for. Defaults to the first superuser found.",
        )
        parser.add_argument(
            "--months", type=int, default=3,
            help="How many months of history to generate (default 3).",
        )

    def handle(self, *args, **options):
        username = options["username"]
        months = options["months"]

        if username:
            try:
                user = User.objects.get(username=username)
            except User.DoesNotExist:
                self.stderr.write(self.style.ERROR(f"No user named '{username}' found."))
                return
        else:
            user = User.objects.filter(is_superuser=True).first()
            if not user:
                self.stderr.write(self.style.ERROR("No superuser found. Create one first with createsuperuser."))
                return

        self.stdout.write(f"Seeding demo data for user: {user.username}")

        # Clear old demo data for this user so re-running the command is safe.
        Transaction.objects.filter(user=user).delete()
        Budget.objects.filter(user=user).delete()

        today = date.today()
        created_count = 0

        for month_offset in range(-months + 1, 1):  # e.g. -2, -1, 0 for months=3
            month_start = today.replace(day=1) + relativedelta(months=month_offset)
            days_in_month = (month_start + relativedelta(months=1) - relativedelta(days=1)).day

            # A handful of expense transactions spread through the month
            num_transactions = random.randint(15, 22)
            for _ in range(num_transactions):
                desc, low, high = random.choice(SAMPLE_DESCRIPTIONS)
                amount = round(random.uniform(low, high), 2)
                txn_day = random.randint(1, min(days_in_month, 28))
                txn_date = month_start.replace(day=txn_day)

                category_name = categorize(desc)
                category, _ = Category.objects.get_or_create(name=category_name)

                Transaction.objects.create(
                    user=user,
                    amount=amount,
                    category=category,
                    description=desc,
                    type=Transaction.EXPENSE,
                    date=txn_date,
                )
                created_count += 1

            # One income entry per month
            desc, low, high = random.choice(INCOME_DESCRIPTIONS)
            amount = round(random.uniform(low, high), 2)
            income_category, _ = Category.objects.get_or_create(name="Salary")
            Transaction.objects.create(
                user=user,
                amount=amount,
                category=income_category,
                description=desc,
                type=Transaction.INCOME,
                date=month_start.replace(day=1),
            )
            created_count += 1

        # Set a few realistic budgets so the alert logic has something to trigger against
        budget_targets = {
            "Food & Dining": 3000,
            "Transport": 1500,
            "Shopping": 4000,
            "Groceries": 2500,
        }
        for cat_name, limit in budget_targets.items():
            category, _ = Category.objects.get_or_create(name=cat_name)
            Budget.objects.create(user=user, category=category, monthly_limit=limit)

        self.stdout.write(self.style.SUCCESS(
            f"Created {created_count} transactions and {len(budget_targets)} budgets "
            f"across {months} month(s) for '{user.username}'."
        ))