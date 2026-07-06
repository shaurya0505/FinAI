# Finance Tracker (Day 1 scaffold)

## Setup
```
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # create your login
python manage.py runserver
```

Visit http://127.0.0.1:8000/ , log in, and go to /transactions/add/ to try it.

## What's implemented (Day 1 + start of Day 2)
- Transaction model (amount, category, description, type, date)
- Category & Budget models
- Full CRUD for transactions (add/edit/delete/list)
- Rule-based auto-categorization (finance/categorization.py) -- leave the
  Category field blank when adding a transaction and it'll guess based on
  keywords in the description
- Dashboard: this month vs last month spend comparison, budget alerts
  (flags categories at 80%+ of their limit), pie chart by category (Chart.js)

## What's next (Day 3-4, per the build plan)
- Seed realistic demo data (management command) instead of manual entry
- Polish templates / maybe swap in Bootstrap for a cleaner look
- Deploy to Render/Railway
- Write final resume bullets based on what's ACTUALLY here -- no invented
  numbers. E.g. "built a rule-based categorization engine mapping
  transaction descriptions to 9 spending categories" is true and defensible.

## Why rule-based categorization instead of ML
This is a deliberate choice, not a shortcut you should feel bad about.
A keyword-matching engine you built and can explain line-by-line is worth
more in an interview than a copied ML pipeline you can't defend. If you
want to upgrade to a real scikit-learn classifier later, this file is the
only place that needs to change -- everything else calls categorize()
without caring how it's implemented.
