"""Create one demo login per role, linked to employees from the sample data.

    python manage.py seed_demo_users

Passwords are for LOCAL DEMO USE ONLY - change them (Users & Roles page) or
delete these users before any real deployment.
"""
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from accounts.models import EmployeeProfile
from pump.models import Employee

User = get_user_model()
PASSWORD = "Pump@12345"

# username, role, designation to look for, branch_id
DEMO = [
    ("admin", "Admin", None, None),
    ("manager", "Manager", "Manager", 1),
    ("cashier", "Cashier", "Cashier", 1),
    ("attendant", "Attendant", "Fuel Attendant", 1),
]


class Command(BaseCommand):
    help = "Create demo users (admin, manager, cashier, attendant)."

    def handle(self, *args, **opts):
        for username, role, designation, branch_id in DEMO:
            user, created = User.objects.get_or_create(username=username)
            user.set_password(PASSWORD)
            user.is_active = True
            user.is_staff = role == "Admin"
            user.save()
            user.groups.set(Group.objects.filter(name=role))
            emp = None
            if designation:
                emp = Employee.objects.filter(designation=designation, branch_id=branch_id).first()
            profile, _ = EmployeeProfile.objects.get_or_create(user=user)
            profile.employee = emp
            profile.save()
            self.stdout.write(f"{'created' if created else 'updated'} {username:<10} role={role:<9} "
                              f"employee={emp.employee_name if emp else '-'}")
        self.stdout.write(self.style.SUCCESS(f"Demo password for all: {PASSWORD}"))
