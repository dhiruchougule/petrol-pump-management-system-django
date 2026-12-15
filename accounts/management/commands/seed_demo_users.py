
"""Create or update the four Petrol Pump Management login accounts."""

from getpass import getpass

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand

from accounts.models import EmployeeProfile
from pump.models import Employee

User = get_user_model()

DEMO = [
    ("dhiru_chougule", "Admin", None, None),
    ("dhiru_manager", "Manager", "Manager", 1),
    ("pratik_chavan", "Attendant", "Fuel Attendant", 1),
    ("ayush_dhanje", "Cashier", "Cashier", 1),
]

OLD_USERNAMES = ["admin", "manager", "cashier", "attendant"]


class Command(BaseCommand):
    help = "Create or update Petrol Pump login accounts."

    def handle(self, *args, **opts):
        password = getpass("Enter the new password for all four accounts: ")

        if not password:
            self.stdout.write(self.style.ERROR("Password cannot be empty."))
            return

        for username, role, designation, branch_id in DEMO:
            user, created = User.objects.get_or_create(username=username)

            user.set_password(password)
            user.is_active = True
            user.is_staff = role == "Admin"
            user.save()

            user.groups.set(Group.objects.filter(name=role))

            emp = None
            if designation:
                emp = Employee.objects.filter(
                    designation=designation,
                    branch_id=branch_id
                ).first()

            profile, _ = EmployeeProfile.objects.get_or_create(user=user)
            profile.employee = emp
            profile.save()

            status = "created" if created else "updated"

            self.stdout.write(
                f"{status}: {username} | Role: {role} | "
                f"Employee: {emp.employee_name if emp else '-'}"
            )

        # Disable the old demo accounts
        User.objects.filter(username__in=OLD_USERNAMES).update(is_active=False)

        self.stdout.write(
            self.style.SUCCESS("All four accounts have been configured.")
        )
