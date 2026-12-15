"""
Sales and purchases are multi-table transactions:

  Sale     -> fuel_sales + sale_details + payments, and tank stock goes DOWN
  Purchase -> fuel_purchases + purchase_details,    and tank stock goes UP

Everything runs inside transaction.atomic(): if any step fails, nothing is saved.
"""
import json
from decimal import ROUND_HALF_UP, Decimal

from django import forms
from django.contrib import messages
from django.db import transaction
from django.forms import formset_factory
from django.shortcuts import redirect, render
from django.utils import timezone

from accounts.roles import ADMIN, ATTENDANT, get_branch_id, get_employee, get_role

from .access import limit_form_choices, role_required, scope_queryset
from .models import (PAYMENT_METHODS, Branch, Employee, FuelPrice, FuelPump, FuelPurchase, FuelSale, FuelTank,
                     Customer, Payment, PurchaseDetail, SaleDetail, Shift, Supplier)

CENT = Decimal("0.01")


def _style(form):
    for f in form.fields.values():
        if isinstance(f.widget, forms.Select):
            f.widget.attrs["class"] = "form-select"
        else:
            f.widget.attrs["class"] = "form-control"
        if isinstance(f, forms.DateField):
            f.widget = forms.DateInput(attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d")


# ---------------------------------------------------------------------------
# SALE
# ---------------------------------------------------------------------------
class SaleForm(forms.Form):
    branch = forms.ModelChoiceField(Branch.objects.all(), empty_label="Select branch")
    pump = forms.ModelChoiceField(FuelPump.objects.select_related("tank__fuel_type", "branch"), empty_label="Select pump")
    quantity = forms.DecimalField(label="Quantity (litres / kg)", min_value=Decimal("0.01"), max_digits=12,
                                  decimal_places=2)
    customer = forms.ModelChoiceField(Customer.objects.all(), required=False, empty_label="Walk-in customer")
    employee = forms.ModelChoiceField(Employee.objects.all(), required=False, label="Served by",
                                      empty_label="— not recorded —")
    payment_method = forms.ChoiceField(choices=PAYMENT_METHODS)
    transaction_reference = forms.CharField(max_length=100, required=False, label="Transaction reference")

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        self.user = user
        _style(self)
        self.fields["quantity"].widget.attrs.update({"step": "0.01", "placeholder": "e.g. 20.00"})
        limit_form_choices(self, user)
        role = get_role(user)
        if role == ATTENDANT:                       # attendants sell as themselves
            emp = get_employee(user)
            self.fields["employee"].queryset = Employee.objects.filter(pk=emp.pk if emp else None)
        if role != ADMIN:
            bid = get_branch_id(user)
            self.fields["branch"].initial = bid
            self.fields["customer"].queryset = Customer.objects.all()

    def clean(self):
        cd = super().clean()
        branch, pump, qty = cd.get("branch"), cd.get("pump"), cd.get("quantity")
        if branch and pump and pump.branch_id != branch.pk:
            self.add_error("pump", "This pump does not belong to the selected branch.")
        if pump:
            if pump.pump_status != "Active":
                self.add_error("pump", f"Pump {pump.pump_number} is {pump.pump_status} and cannot dispense fuel.")
            price = FuelPrice.current_for(pump.tank.fuel_type, timezone.now().date())
            if price is None:
                self.add_error("pump", f"No price is set for {pump.tank.fuel_type}. Add one under Fuel Prices.")
            cd["price"] = price
        emp = cd.get("employee")
        if emp and branch and emp.branch_id != branch.pk:
            self.add_error("employee", "This employee works at a different branch.")
        if get_role(self.user) == ATTENDANT and not emp:
            me = get_employee(self.user)
            if me:
                cd["employee"] = me
        return cd


def _find_shift(employee, when):
    if not employee:
        return None
    return Shift.objects.filter(employee=employee, shift_date=when.date(), start_time__lte=when.time(),
                                end_time__gte=when.time()).first()


@role_required("Admin", "Manager", "Cashier", "Attendant")
def sale_create(request):
    form = SaleForm(request.POST or None, user=request.user)
    if request.method == "POST" and form.is_valid():
        cd = form.cleaned_data
        qty = cd["quantity"]
        try:
            with transaction.atomic():
                tank = FuelTank.objects.select_for_update().get(pk=cd["pump"].tank_id)
                if qty > tank.stock:
                    raise ValueError(f"Only {tank.stock:,.2f} L left in tank {tank.tank_number}.")
                price = cd["price"]
                total = (qty * price).quantize(CENT, ROUND_HALF_UP)
                now = timezone.now().replace(microsecond=0)
                sale = FuelSale.objects.create(
                    branch=cd["branch"], customer=cd["customer"], employee=cd.get("employee"), pump=cd["pump"],
                    shift=_find_shift(cd.get("employee"), now), sale_date=now, total_amount=total)
                SaleDetail.objects.create(sale=sale, fuel_type=tank.fuel_type, quantity=qty, unit_price=price,
                                          total_price=total)
                Payment.objects.create(sale=sale, payment_method=cd["payment_method"], amount=total,
                                       payment_date=now, transaction_reference=cd["transaction_reference"] or None)
                tank.current_stock = tank.stock - qty
                tank.save(update_fields=["current_stock"])
        except ValueError as exc:
            form.add_error("quantity", str(exc))
        else:
            messages.success(request, f"Sale #{sale.pk} recorded — {total:,.2f} received by {cd['payment_method']}.")
            return redirect("crud_detail", key="sales", pk=sale.pk)

    pumps = scope_queryset(FuelPump.objects.select_related("tank__fuel_type"), request.user, "branch")
    pump_data = {}
    for p in pumps:
        price = FuelPrice.current_for(p.tank.fuel_type, timezone.now().date())
        pump_data[p.pk] = {"branch": p.branch_id, "label": p.pump_number, "fuel": p.tank.fuel_type.fuel_name,
                           "price": str(price) if price is not None else None, "stock": str(p.tank.stock),
                           "status": p.pump_status}
    return render(request, "pump/sale_form.html", {"form": form, "pump_data": pump_data})


# ---------------------------------------------------------------------------
# PURCHASE
# ---------------------------------------------------------------------------
class PurchaseForm(forms.Form):
    branch = forms.ModelChoiceField(Branch.objects.all(), empty_label="Select branch")
    supplier = forms.ModelChoiceField(Supplier.objects.all(), empty_label="Select supplier")
    purchase_date = forms.DateField(initial=lambda: timezone.now().date())
    invoice_number = forms.CharField(max_length=50)
    employee = forms.ModelChoiceField(Employee.objects.all(), required=False, label="Received by",
                                      empty_label="— not recorded —")

    def __init__(self, *args, user, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        limit_form_choices(self, user)
        if get_role(user) != ADMIN:
            self.fields["branch"].initial = get_branch_id(user)

    def clean(self):
        cd = super().clean()
        if cd.get("employee") and cd.get("branch") and cd["employee"].branch_id != cd["branch"].pk:
            self.add_error("employee", "This employee works at a different branch.")
        if cd.get("supplier") and cd.get("invoice_number"):
            if FuelPurchase.objects.filter(supplier=cd["supplier"], invoice_number=cd["invoice_number"]).exists():
                self.add_error("invoice_number", "This supplier invoice number is already recorded.")
        return cd


class PurchaseLineForm(forms.Form):
    tank = forms.ModelChoiceField(FuelTank.objects.select_related("fuel_type", "branch"), required=False,
                                  empty_label="— tank —")
    quantity = forms.DecimalField(min_value=Decimal("0.01"), max_digits=12, decimal_places=2, required=False)
    unit_price = forms.DecimalField(min_value=Decimal("0.01"), max_digits=10, decimal_places=2, required=False,
                                    label="Rate")

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        _style(self)
        for n in ("quantity", "unit_price"):
            self.fields[n].widget.attrs["step"] = "0.01"

    def clean(self):
        cd = super().clean()
        filled = [bool(cd.get(k)) for k in ("tank", "quantity", "unit_price")]
        if any(filled) and not all(filled):
            raise forms.ValidationError("Fill tank, quantity and rate — or leave the whole line empty.")
        return cd


PurchaseLineSet = formset_factory(PurchaseLineForm, extra=3)


@role_required("Admin", "Manager")
def purchase_create(request):
    form = PurchaseForm(request.POST or None, user=request.user)
    formset = PurchaseLineSet(request.POST or None, prefix="lines")
    tanks = scope_queryset(FuelTank.objects.select_related("fuel_type", "branch"), request.user, "branch")
    for lf in formset:
        lf.fields["tank"].queryset = tanks

    if request.method == "POST" and form.is_valid() and formset.is_valid():
        lines = [lf.cleaned_data for lf in formset if lf.cleaned_data.get("tank")]
        if not lines:
            messages.error(request, "Add at least one fuel line to the invoice.")
        else:
            cd = form.cleaned_data
            problems, added = [], {}
            for ln in lines:
                if ln["tank"].branch_id != cd["branch"].pk:
                    problems.append(f"Tank {ln['tank'].tank_number} is not at {cd['branch']}.")
                added[ln["tank"].pk] = added.get(ln["tank"].pk, Decimal("0")) + ln["quantity"]
            if not problems:
                try:
                    with transaction.atomic():
                        locked = {t.pk: t for t in FuelTank.objects.select_for_update().filter(pk__in=added)}
                        for pk, qty in added.items():
                            t = locked[pk]
                            if t.stock + qty > t.capacity:
                                problems.append(f"Tank {t.tank_number} cannot hold {qty:,.2f} L more "
                                                f"(free space {t.capacity - t.stock:,.2f} L).")
                        if problems:
                            raise ValueError
                        total = sum((ln["quantity"] * ln["unit_price"]).quantize(CENT, ROUND_HALF_UP) for ln in lines)
                        purchase = FuelPurchase.objects.create(
                            branch=cd["branch"], supplier=cd["supplier"], employee=cd.get("employee"),
                            purchase_date=cd["purchase_date"], invoice_number=cd["invoice_number"], total_amount=total)
                        for ln in lines:
                            PurchaseDetail.objects.create(
                                purchase=purchase, fuel_type=ln["tank"].fuel_type, tank=ln["tank"],
                                quantity=ln["quantity"], unit_price=ln["unit_price"],
                                total_price=(ln["quantity"] * ln["unit_price"]).quantize(CENT, ROUND_HALF_UP))
                        for pk, qty in added.items():
                            locked[pk].current_stock = locked[pk].stock + qty
                            locked[pk].save(update_fields=["current_stock"])
                except ValueError:
                    pass
                else:
                    messages.success(request, f"Purchase {purchase.invoice_number} recorded — tank stock updated.")
                    return redirect("crud_detail", key="purchases", pk=purchase.pk)
            for p in problems:
                messages.error(request, p)

    tank_data = {t.pk: {"branch": t.branch_id, "label": f"{t.tank_number} · {t.fuel_type} "
                        f"({t.stock:,.0f}/{t.capacity:,.0f} L)"} for t in tanks}
    return render(request, "pump/purchase_form.html", {"form": form, "formset": formset, "tank_data": tank_data})
