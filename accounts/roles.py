"""Role helpers. Roles are Django Groups; superusers are always Admin."""
ADMIN, MANAGER, CASHIER, ATTENDANT = "Admin", "Manager", "Cashier", "Attendant"
ROLES = [ADMIN, MANAGER, CASHIER, ATTENDANT]
ROLE_LABELS = {
    ADMIN: "Administrator",
    MANAGER: "Branch Manager",
    CASHIER: "Cashier",
    ATTENDANT: "Fuel Attendant",
}


def get_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return ADMIN
    names = set(user.groups.values_list("name", flat=True))
    for role in ROLES:
        if role in names:
            return role
    return None


def get_employee(user):
    profile = getattr(user, "profile", None) if user.is_authenticated else None
    return profile.employee if profile and profile.employee_id else None


def get_branch_id(user):
    """Branch the user is limited to, or None for Admin (all branches)."""
    emp = get_employee(user)
    return emp.branch_id if emp else None


def sees_all_branches(user):
    return get_role(user) == ADMIN
