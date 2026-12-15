from django import forms
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.contrib.auth.password_validation import validate_password

from pump.models import Employee

from .roles import ROLES, get_employee, get_role

User = get_user_model()


class UserForm(forms.Form):
    username = forms.CharField(max_length=150)
    role = forms.ChoiceField(choices=[(r, r) for r in ROLES])
    employee = forms.ModelChoiceField(
        Employee.objects.select_related("branch"), required=False, empty_label="— not linked —",
        help_text="Link the login to an employee so the user is limited to that employee's branch. "
                  "Required for Manager, Cashier and Attendant.")
    password = forms.CharField(widget=forms.PasswordInput, required=False, strip=False)
    is_active = forms.BooleanField(required=False, initial=True, label="Account is active")

    def __init__(self, *args, user_obj=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.user_obj = user_obj
        self.fields["employee"].label_from_instance = lambda e: f"{e.employee_name} — {e.designation} ({e.branch})"
        for f in self.fields.values():
            f.widget.attrs["class"] = ("form-check-input" if isinstance(f.widget, forms.CheckboxInput)
                                       else "form-select" if isinstance(f.widget, forms.Select) else "form-control")
        if user_obj:
            self.fields["password"].help_text = "Leave blank to keep the current password."
            self.initial = {"username": user_obj.username, "role": get_role(user_obj), "employee": get_employee(user_obj),
                            "is_active": user_obj.is_active}
        else:
            self.fields["password"].required = True

    def clean_username(self):
        u = self.cleaned_data["username"]
        qs = User.objects.filter(username__iexact=u)
        if self.user_obj:
            qs = qs.exclude(pk=self.user_obj.pk)
        if qs.exists():
            raise forms.ValidationError("This username is already taken.")
        return u

    def clean_password(self):
        pw = self.cleaned_data["password"]
        if pw:
            validate_password(pw, self.user_obj)
        return pw

    def clean(self):
        cd = super().clean()
        if cd.get("role") and cd["role"] != "Admin" and not cd.get("employee"):
            self.add_error("employee", "Choose an employee (this decides the user's branch).")
        return cd

    def save(self):
        cd = self.cleaned_data
        user = self.user_obj or User()
        user.username = cd["username"]
        user.is_active = cd["is_active"]
        if cd["password"]:
            user.set_password(cd["password"])
        user.save()
        user.groups.set(Group.objects.filter(name=cd["role"]))
        from .models import EmployeeProfile
        profile, _ = EmployeeProfile.objects.get_or_create(user=user)
        profile.employee = cd["employee"]
        profile.save()
        return user
