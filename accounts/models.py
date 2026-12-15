from django.conf import settings
from django.db import models


class EmployeeProfile(models.Model):
    """Links a Django login (User) to a row of the existing `employees` table.

    The user's ROLE comes from the Django Group they belong to
    (Admin / Manager / Cashier / Attendant); their BRANCH comes from the employee.
    """

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="profile")
    employee = models.ForeignKey(
        "pump.Employee",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        db_constraint=False,
        related_name="logins",
    )

    def __str__(self):
        return f"Profile of {self.user}"
