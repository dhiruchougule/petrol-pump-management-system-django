"""Who may see/do what, and which rows they may see (branch scoping)."""
from functools import wraps

from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from accounts.roles import ADMIN, ATTENDANT, get_branch_id, get_employee, get_role


def role_required(*roles):
    """View decorator: user must be logged in AND hold one of ``roles``."""
    def decorator(view):
        @wraps(view)
        @login_required
        def wrapper(request, *args, **kwargs):
            if get_role(request.user) not in roles:
                return render(request, "403.html", status=403)
            return view(request, *args, **kwargs)
        return wrapper
    return decorator


def scope_queryset(qs, user, branch_lookup=None, own_lookup=None):
    """Limit ``qs`` to what ``user`` may see.

    Admin -> everything.  Others -> only their own branch (``branch_lookup``).
    Fuel Attendants are further limited to their own rows (``own_lookup``).
    Tables with no branch (customers, suppliers, fuel types) are shared by all.
    """
    role = get_role(user)
    if role == ADMIN:
        return qs
    if branch_lookup:
        bid = get_branch_id(user)
        if bid is None:
            return qs.none()
        qs = qs.filter(**{branch_lookup: bid})
    if role == ATTENDANT and own_lookup:
        emp = get_employee(user)
        if emp is None:
            return qs.none()
        qs = qs.filter(**{own_lookup: emp.pk})
    return qs


# Lookup used to scope each model's choices in forms (None = shared table)
CHOICE_SCOPE = {
    "Branch": "pk",
    "Employee": "branch",
    "FuelPump": "branch",
    "FuelTank": "branch",
    "Shift": "branch",
}


def limit_form_choices(form, user):
    """Non-admin users can only pick related rows from their own branch."""
    for field in form.fields.values():
        qs = getattr(field, "queryset", None)
        if qs is None:
            continue
        lookup = CHOICE_SCOPE.get(qs.model.__name__)
        if lookup:
            field.queryset = scope_queryset(qs, user, lookup)
