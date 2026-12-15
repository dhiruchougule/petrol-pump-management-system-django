"""
The CRUD registry.

Every simple module (branches, tanks, customers ...) is described ONCE here as
a ``Spec``.  The generic views in ``crud_views.py`` read these specs to build
the list, add, edit, detail and delete pages - so adding a new module is just
adding a few lines to this file.

A column is ``(label, "attribute.path", kind)`` where kind is one of
text | money | qty | date | datetime | time | badge | pct
"""
from dataclasses import dataclass, field
from typing import Callable, Optional

from django.core.exceptions import ValidationError

from accounts.roles import ADMIN, ATTENDANT, CASHIER, MANAGER
from . import models as m

A, M, C, F = ADMIN, MANAGER, CASHIER, ATTENDANT
ALL = (A, M, C, F)


@dataclass
class Related:
    """A table shown on a detail page (e.g. the tanks of a branch)."""
    title: str
    queryset: Callable          # obj -> QuerySet
    columns: list
    select: tuple = ()


@dataclass
class Spec:
    key: str
    model: type
    title: str                  # singular, e.g. "Branch"
    plural: str
    icon: str
    columns: list
    fields: list = field(default_factory=list)          # form fields ([] = read-only)
    search: list = field(default_factory=list)
    filters: list = field(default_factory=list)         # [(field_name, label)]
    view_roles: tuple = ALL
    create_roles: tuple = ()
    edit_roles: tuple = ()
    delete_roles: tuple = ()
    branch_lookup: Optional[str] = None
    own_lookup: Optional[str] = None
    select: tuple = ()
    create_url: Optional[str] = None                    # custom "add" page (sales, purchases)
    related: list = field(default_factory=list)
    validators: list = field(default_factory=list)
    subtitle: str = ""

    @property
    def pk_name(self):
        return self.model._meta.pk.name


# --- cross-field validators (run inside the form's clean()) -----------------
def _same_branch(field_name, label):
    def check(cd):
        obj, branch = cd.get(field_name), cd.get("branch")
        if obj and branch and obj.branch_id != branch.pk:
            raise ValidationError(f"The selected {label} does not belong to the selected branch.")
    return check


def _pump_tank_fuel(cd):
    _same_branch("tank", "tank")(cd)


REGISTRY: dict = {}


def register(spec: Spec):
    REGISTRY[spec.key] = spec
    return spec


register(Spec(
    key="branches", model=m.Branch, title="Branch", plural="Branches", icon="bi-buildings",
    subtitle="Petrol pump locations",
    columns=[("Branch", "branch_name", "text"), ("City", "city", "text"), ("State", "state", "text"),
             ("Contact", "contact_number", "text"), ("Address", "address", "text")],
    fields=["branch_name", "address", "city", "state", "contact_number"],
    search=["branch_name", "city", "address", "state"], filters=[("city", "City")],
    view_roles=(A, M), create_roles=(A,), edit_roles=(A, M), delete_roles=(A,),
    branch_lookup="pk",
    related=[
        Related("Fuel tanks", lambda o: o.tanks.select_related("fuel_type"),
                [("Tank", "tank_number", "text"), ("Fuel", "fuel_type", "text"),
                 ("Stock (L)", "current_stock", "qty"), ("Capacity (L)", "capacity", "qty"),
                 ("Level", "percent_full", "pct")]),
        Related("Employees", lambda o: o.employees.all(),
                [("Name", "employee_name", "text"), ("Role", "designation", "text"), ("Phone", "phone", "text")]),
        Related("Recent sales", lambda o: o.sales.select_related("pump")[:8],
                [("Sale", "pk", "text"), ("Date", "sale_date", "datetime"), ("Pump", "pump", "text"),
                 ("Amount", "total_amount", "money")]),
    ],
))

register(Spec(
    key="tanks", model=m.FuelTank, title="Fuel Tank", plural="Fuel Tanks", icon="bi-fuel-pump",
    subtitle="Live stock levels per tank",
    columns=[("Branch", "branch.branch_name", "text"), ("Tank", "tank_number", "text"),
             ("Fuel", "fuel_type.fuel_name", "badge"), ("Stock (L)", "current_stock", "qty"),
             ("Capacity (L)", "capacity", "qty"), ("Level", "percent_full", "pct")],
    fields=["branch", "fuel_type", "tank_number", "capacity", "current_stock"],
    search=["tank_number", "branch__branch_name", "fuel_type__fuel_name"],
    filters=[("branch", "Branch"), ("fuel_type", "Fuel")],
    view_roles=ALL, create_roles=(A, M), edit_roles=(A, M), delete_roles=(A,),
    branch_lookup="branch", select=("branch", "fuel_type"),
    related=[Related("Pumps on this tank", lambda o: o.pumps.all(),
                     [("Pump", "pump_number", "text"), ("Status", "pump_status", "badge")]),
             Related("Purchases into this tank", lambda o: o.purchase_items.select_related("purchase")[:8],
                     [("Invoice", "purchase", "text"), ("Quantity (L)", "quantity", "qty"),
                      ("Rate", "unit_price", "money"), ("Total", "total_price", "money")])],
))

register(Spec(
    key="pumps", model=m.FuelPump, title="Pump", plural="Pumps", icon="bi-ev-station",
    subtitle="Dispensing pumps and their tanks",
    columns=[("Branch", "branch.branch_name", "text"), ("Pump", "pump_number", "text"),
             ("Tank", "tank", "text"), ("Fuel", "tank.fuel_type", "badge"), ("Status", "pump_status", "badge")],
    fields=["branch", "tank", "pump_number", "pump_status"],
    search=["pump_number", "branch__branch_name"],
    filters=[("branch", "Branch"), ("pump_status", "Status")],
    view_roles=ALL, create_roles=(A, M), edit_roles=(A, M), delete_roles=(A,),
    branch_lookup="branch", select=("branch", "tank__fuel_type"), validators=[_pump_tank_fuel],
    related=[Related("Recent sales on this pump", lambda o: o.sales.all()[:8],
                     [("Sale", "pk", "text"), ("Date", "sale_date", "datetime"), ("Amount", "total_amount", "money")])],
))

register(Spec(
    key="fuel-types", model=m.FuelType, title="Fuel Type", plural="Fuel Types", icon="bi-droplet-half",
    subtitle="Petrol, Diesel, CNG and more",
    columns=[("Fuel", "fuel_name", "badge"), ("Description", "description", "text")],
    fields=["fuel_name", "description"], search=["fuel_name", "description"],
    view_roles=ALL, create_roles=(A,), edit_roles=(A,), delete_roles=(A,),
))

register(Spec(
    key="prices", model=m.FuelPrice, title="Fuel Price", plural="Fuel Prices", icon="bi-tag",
    subtitle="The newest price effective today is used for new sales",
    columns=[("Fuel", "fuel_type.fuel_name", "badge"), ("Price / unit", "price", "money"),
             ("Effective from", "effective_date", "date")],
    fields=["fuel_type", "price", "effective_date"], filters=[("fuel_type", "Fuel")],
    search=["fuel_type__fuel_name"], select=("fuel_type",),
    view_roles=ALL, create_roles=(A,), edit_roles=(A,), delete_roles=(A,),
))

register(Spec(
    key="customers", model=m.Customer, title="Customer", plural="Customers", icon="bi-people",
    subtitle="Registered customers and their purchase history",
    columns=[("Name", "customer_name", "text"), ("Phone", "phone", "text"), ("Email", "email", "text"),
             ("Address", "address", "text")],
    fields=["customer_name", "phone", "email", "address"],
    search=["customer_name", "phone", "email", "address"],
    view_roles=(A, M, C), create_roles=(A, M, C), edit_roles=(A, M, C), delete_roles=(A, M),
    related=[Related("Purchase history", lambda o: o.sales.select_related("branch", "pump"),
                     [("Sale", "pk", "text"), ("Date", "sale_date", "datetime"), ("Branch", "branch", "text"),
                      ("Pump", "pump", "text"), ("Amount", "total_amount", "money")])],
))

register(Spec(
    key="employees", model=m.Employee, title="Employee", plural="Employees", icon="bi-person-badge",
    subtitle="Staff profiles, roles and salaries",
    columns=[("Name", "employee_name", "text"), ("Branch", "branch.branch_name", "text"),
             ("Role", "designation", "badge"), ("Phone", "phone", "text"), ("Salary", "salary", "money"),
             ("Hired", "hire_date", "date")],
    fields=["employee_name", "branch", "designation", "phone", "email", "salary", "hire_date"],
    search=["employee_name", "phone", "email", "designation"],
    filters=[("branch", "Branch"), ("designation", "Role")],
    view_roles=(A, M), create_roles=(A, M), edit_roles=(A, M), delete_roles=(A,),
    branch_lookup="branch", select=("branch",),
    related=[Related("Shifts", lambda o: o.shifts.all()[:10],
                     [("Date", "shift_date", "date"), ("Start", "start_time", "time"), ("End", "end_time", "time")]),
             Related("Recent sales handled", lambda o: o.sales.all()[:8],
                     [("Sale", "pk", "text"), ("Date", "sale_date", "datetime"), ("Amount", "total_amount", "money")])],
))

register(Spec(
    key="shifts", model=m.Shift, title="Shift", plural="Shifts", icon="bi-clock-history",
    subtitle="Employee shifts and shift-wise sales",
    columns=[("Date", "shift_date", "date"), ("Employee", "employee.employee_name", "text"),
             ("Branch", "branch.branch_name", "text"), ("Start", "start_time", "time"), ("End", "end_time", "time"),
             ("Sales", "sales_total", "money")],
    fields=["branch", "employee", "shift_date", "start_time", "end_time"],
    search=["employee__employee_name", "branch__branch_name"], filters=[("branch", "Branch")],
    view_roles=(A, M), create_roles=(A, M), edit_roles=(A, M), delete_roles=(A, M),
    branch_lookup="branch", select=("branch", "employee"), validators=[_same_branch("employee", "employee")],
    related=[Related("Sales during this shift", lambda o: o.sales.select_related("pump"),
                     [("Sale", "pk", "text"), ("Time", "sale_date", "datetime"), ("Pump", "pump", "text"),
                      ("Amount", "total_amount", "money")])],
))

register(Spec(
    key="suppliers", model=m.Supplier, title="Supplier", plural="Suppliers", icon="bi-shop",
    subtitle="Fuel suppliers",
    columns=[("Supplier", "supplier_name", "text"), ("Contact", "contact_person", "text"),
             ("Phone", "phone", "text"), ("Email", "email", "text"), ("Address", "address", "text")],
    fields=["supplier_name", "contact_person", "phone", "email", "address"],
    search=["supplier_name", "contact_person", "phone", "email"],
    view_roles=(A, M), create_roles=(A, M), edit_roles=(A, M), delete_roles=(A,),
    related=[Related("Purchases from this supplier", lambda o: o.purchases.select_related("branch"),
                     [("Invoice", "invoice_number", "text"), ("Date", "purchase_date", "date"),
                      ("Branch", "branch", "text"), ("Amount", "total_amount", "money")])],
))

register(Spec(
    key="purchases", model=m.FuelPurchase, title="Purchase", plural="Purchases", icon="bi-truck",
    subtitle="Fuel purchase invoices (each purchase also increases tank stock)",
    columns=[("Invoice", "invoice_number", "text"), ("Date", "purchase_date", "date"),
             ("Branch", "branch.branch_name", "text"), ("Supplier", "supplier.supplier_name", "text"),
             ("Amount", "total_amount", "money")],
    search=["invoice_number", "supplier__supplier_name", "branch__branch_name"],
    filters=[("branch", "Branch"), ("supplier", "Supplier")],
    view_roles=(A, M), branch_lookup="branch", select=("branch", "supplier"), create_roles=(A, M),
    create_url="purchase_create",
    related=[Related("Invoice items", lambda o: o.items.select_related("fuel_type", "tank"),
                     [("Fuel", "fuel_type", "badge"), ("Tank", "tank", "text"), ("Quantity (L)", "quantity", "qty"),
                      ("Rate", "unit_price", "money"), ("Total", "total_price", "money")])],
))

register(Spec(
    key="sales", model=m.FuelSale, title="Sale", plural="Sales", icon="bi-receipt",
    subtitle="Every fuel sale with its items and payment",
    columns=[("Sale #", "pk", "text"), ("Date & time", "sale_date", "datetime"),
             ("Branch", "branch.branch_name", "text"), ("Pump", "pump.pump_number", "text"),
             ("Customer", "customer", "text"), ("Payment", "payment_method", "badge"),
             ("Amount", "total_amount", "money")],
    search=["customer__customer_name", "pump__pump_number", "branch__branch_name"],
    filters=[("branch", "Branch")],
    view_roles=ALL, create_roles=ALL, branch_lookup="branch", own_lookup="employee",
    select=("branch", "pump", "customer"), create_url="sale_create",
    related=[Related("Items", lambda o: o.items.select_related("fuel_type"),
                     [("Fuel", "fuel_type", "badge"), ("Quantity (L)", "quantity", "qty"),
                      ("Rate", "unit_price", "money"), ("Total", "total_price", "money")]),
             Related("Payments", lambda o: o.payments.all(),
                     [("Method", "payment_method", "badge"), ("Amount", "amount", "money"),
                      ("Paid at", "payment_date", "datetime"), ("Reference", "transaction_reference", "text")])],
))

register(Spec(
    key="payments", model=m.Payment, title="Payment", plural="Payments", icon="bi-credit-card-2-front",
    subtitle="Payment records (amounts are fixed to protect the books; method/reference can be corrected)",
    columns=[("Payment #", "pk", "text"), ("Sale", "sale", "text"), ("Method", "payment_method", "badge"),
             ("Amount", "amount", "money"), ("Paid at", "payment_date", "datetime"),
             ("Reference", "transaction_reference", "text")],
    fields=["payment_method", "transaction_reference"],
    search=["transaction_reference", "payment_method"], filters=[("payment_method", "Method")],
    view_roles=(A, M, C), edit_roles=(A, M), branch_lookup="sale__branch", select=("sale",),
))

register(Spec(
    key="expenses", model=m.Expense, title="Expense", plural="Expenses", icon="bi-wallet2",
    subtitle="Operational expenses by branch",
    columns=[("Date", "expense_date", "date"), ("Category", "expense_category", "badge"),
             ("Branch", "branch.branch_name", "text"), ("Amount", "amount", "money"),
             ("Description", "description", "text")],
    fields=["branch", "expense_category", "amount", "expense_date", "employee", "description"],
    search=["expense_category", "description", "branch__branch_name"],
    filters=[("branch", "Branch"), ("expense_category", "Category")],
    view_roles=(A, M), create_roles=(A, M), edit_roles=(A, M), delete_roles=(A, M),
    branch_lookup="branch", select=("branch",), validators=[_same_branch("employee", "employee")],
))

register(Spec(
    key="maintenance", model=m.Maintenance, title="Maintenance Record", plural="Maintenance", icon="bi-tools",
    subtitle="Equipment servicing and repairs",
    columns=[("Date", "maintenance_date", "date"), ("Type", "maintenance_type", "text"),
             ("Branch", "branch.branch_name", "text"), ("Pump", "pump", "text"), ("Cost", "cost", "money"),
             ("Status", "maintenance_status", "badge")],
    fields=["branch", "pump", "employee", "maintenance_date", "maintenance_type", "description", "cost",
            "maintenance_status"],
    search=["maintenance_type", "description", "branch__branch_name"],
    filters=[("branch", "Branch"), ("maintenance_status", "Status")],
    view_roles=(A, M), create_roles=(A, M), edit_roles=(A, M), delete_roles=(A, M),
    branch_lookup="branch", select=("branch", "pump"),
    validators=[_same_branch("pump", "pump"), _same_branch("employee", "employee")],
))

# model -> registry key, used to link foreign-key values to their detail page
MODEL_KEYS = {s.model: s.key for s in REGISTRY.values()}
