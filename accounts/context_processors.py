from django.urls import reverse

from .roles import ADMIN, ATTENDANT, CASHIER, MANAGER, ROLE_LABELS, get_employee, get_role

A, M, C, F = ADMIN, MANAGER, CASHIER, ATTENDANT
ALL = (A, M, C, F)

# (section title, [(label, url_name, url_args, icon, roles)])
NAV = [
    ("Overview", [("Dashboard", "dashboard", (), "bi-speedometer2", ALL)]),
    ("Operations", [
        ("New Sale", "sale_create", (), "bi-plus-circle", ALL),
        ("Sales", "crud_list", ("sales",), "bi-receipt", ALL),
        ("Payments", "crud_list", ("payments",), "bi-credit-card-2-front", (A, M, C)),
        ("Customers", "crud_list", ("customers",), "bi-people", (A, M, C)),
    ]),
    ("Fuel & Stock", [
        ("Fuel Tanks", "crud_list", ("tanks",), "bi-fuel-pump", ALL),
        ("Pumps", "crud_list", ("pumps",), "bi-ev-station", ALL),
        ("Fuel Types", "crud_list", ("fuel-types",), "bi-droplet-half", ALL),
        ("Fuel Prices", "crud_list", ("prices",), "bi-tag", ALL),
    ]),
    ("Purchasing", [
        ("Purchases", "crud_list", ("purchases",), "bi-truck", (A, M)),
        ("Suppliers", "crud_list", ("suppliers",), "bi-shop", (A, M)),
    ]),
    ("People", [
        ("Branches", "crud_list", ("branches",), "bi-buildings", (A, M)),
        ("Employees", "crud_list", ("employees",), "bi-person-badge", (A, M)),
        ("Shifts", "crud_list", ("shifts",), "bi-clock-history", (A, M)),
    ]),
    ("Finance", [
        ("Expenses", "crud_list", ("expenses",), "bi-wallet2", (A, M)),
        ("Maintenance", "crud_list", ("maintenance",), "bi-tools", (A, M)),
        ("Reports", "reports_index", (), "bi-graph-up-arrow", (A, M)),
    ]),
    ("Administration", [("Users & Roles", "user_list", (), "bi-shield-lock", (A,))]),
]


def navigation(request):
    user = request.user
    if not user.is_authenticated:
        return {}
    role = get_role(user)
    emp = get_employee(user)
    sections, all_items = [], []
    for title, items in NAV:
        visible = [i for i in items if role in i[4]]
        if visible:
            built = [{"label": l, "href": reverse(n, args=a), "icon": ic, "active": False}
                     for l, n, a, ic, _ in visible]
            all_items += built
            sections.append({"title": title, "items": built})
    # the longest matching link wins, so /sales/new/ highlights "New Sale" only
    path = request.path
    matches = [i for i in all_items if path == i["href"] or (i["href"] != "/" and path.startswith(i["href"]))]
    if matches:
        max(matches, key=lambda i: len(i["href"]))["active"] = True
    return {
        "nav_sections": sections,
        "role": role,
        "role_label": ROLE_LABELS.get(role, "No role assigned"),
        "my_employee": emp,
    }
