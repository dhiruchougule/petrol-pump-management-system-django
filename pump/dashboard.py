"""Dashboard: headline numbers, charts and alerts (scoped to the user's branch)."""
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, F, Max, Sum
from django.db.models.functions import TruncDate
from django.shortcuts import render
from django.utils import timezone

from accounts.roles import ADMIN, ATTENDANT, get_role

from .access import role_required, scope_queryset
from .models import (Branch, Employee, Expense, FuelPurchase, FuelSale, FuelTank, FuelType, Maintenance, Payment,
                     SaleDetail)

ZERO = Decimal("0")


def _f(x):
    return float(x or 0)


@role_required("Admin", "Manager", "Cashier", "Attendant")
def dashboard(request):
    user, role = request.user, get_role(request.user)
    sales = scope_queryset(FuelSale.objects.all(), user, "branch", "employee")
    tanks = scope_queryset(FuelTank.objects.select_related("branch", "fuel_type"), user, "branch")
    branches = scope_queryset(Branch.objects.all(), user, "pk")

    today = timezone.now().date()
    latest = sales.aggregate(d=Max("sale_date"))["d"]
    ref = today if sales.filter(sale_date__date=today).exists() else (latest.date() if latest else today)
    ref_label = "Today" if ref == today else ref.strftime("Latest day · %d %b %Y")

    day = sales.filter(sale_date__date=ref).aggregate(t=Sum("total_amount"), n=Count("pk"))
    month = sales.filter(sale_date__year=ref.year, sale_date__month=ref.month).aggregate(t=Sum("total_amount"))
    total_rev = sales.aggregate(t=Sum("total_amount"))["t"]

    # stock by fuel type
    stock_by_fuel = []
    for ft in FuelType.objects.all():
        ts = [t for t in tanks if t.fuel_type_id == ft.pk]
        if ts:
            cap = sum(t.capacity for t in ts)
            cur = sum(t.stock for t in ts)
            stock_by_fuel.append({"name": ft.fuel_name, "stock": cur, "capacity": cap,
                                  "pct": round(float(cur / cap * 100), 1) if cap else 0})
    total_stock = sum(s["stock"] for s in stock_by_fuel)

    low = [t for t in tanks if t.stock_level != "ok"]
    low.sort(key=lambda t: t.percent_full)

    # revenue trend: last 14 days up to ref
    start = ref - timedelta(days=13)
    by_day = {r["d"]: r["t"] for r in sales.filter(sale_date__date__gte=start, sale_date__date__lte=ref)
              .annotate(d=TruncDate("sale_date")).values("d").annotate(t=Sum("total_amount"))}
    trend_labels, trend_vals = [], []
    for i in range(14):
        d = start + timedelta(days=i)
        trend_labels.append(d.strftime("%d %b"))
        trend_vals.append(_f(by_day.get(d)))

    # branch performance
    perf = []
    for b in branches:
        s = sales.filter(branch=b).aggregate(t=Sum("total_amount"), n=Count("pk"))
        perf.append({"name": b.branch_name, "revenue": s["t"] or ZERO, "sales": s["n"],
                     "stock": sum(t.stock for t in tanks if t.branch_id == b.pk)})
    perf.sort(key=lambda r: r["revenue"], reverse=True)
    max_rev = max([float(p["revenue"]) for p in perf] or [1]) or 1
    for p in perf:
        p["bar"] = round(float(p["revenue"]) / max_rev * 100)

    # payment mix
    pay_mix = (Payment.objects.filter(sale__in=sales).values("payment_method")
               .annotate(t=Sum("amount")).order_by("-t"))

    # fuel volume sold
    vol = (SaleDetail.objects.filter(sale__in=sales).values(name=F("fuel_type__fuel_name"))
           .annotate(q=Sum("quantity")).order_by("-q"))

    finance = role in (ADMIN, "Manager")
    exp_month = purchases_month = None
    if finance:
        e = scope_queryset(Expense.objects.all(), user, "branch")
        mt = scope_queryset(Maintenance.objects.all(), user, "branch")
        p = scope_queryset(FuelPurchase.objects.all(), user, "branch")
        exp_month = (e.filter(expense_date__year=ref.year, expense_date__month=ref.month).aggregate(t=Sum("amount"))["t"] or ZERO) + \
                    (mt.filter(maintenance_date__year=ref.year, maintenance_date__month=ref.month).aggregate(t=Sum("cost"))["t"] or ZERO)
        purchases_month = p.filter(purchase_date__year=ref.year, purchase_date__month=ref.month).aggregate(t=Sum("total_amount"))["t"] or ZERO

    net_month = (month["t"] or ZERO) - (purchases_month or ZERO) - (exp_month or ZERO)
    employees = scope_queryset(Employee.objects.all(), user, "branch").count()

    ctx = {
        "ref_label": ref_label, "total_rev": total_rev or ZERO, "day": day, "month_total": month["t"] or ZERO,
        "total_stock": total_stock, "stock_by_fuel": stock_by_fuel, "employees": employees,
        "branch_count": branches.count(), "low": low, "perf": perf, "finance": finance,
        "exp_month": exp_month, "net_month": net_month, "purchases_month": purchases_month,
        "recent": sales.select_related("branch", "pump", "customer").prefetch_related("payments")[:8],
        "is_attendant": role == ATTENDANT,
        "chart": {
            "trend": {"labels": trend_labels, "values": trend_vals},
            "payments": {"labels": [r["payment_method"] for r in pay_mix], "values": [_f(r["t"]) for r in pay_mix]},
            "volume": {"labels": [r["name"] for r in vol], "values": [_f(r["q"]) for r in vol]},
            "branches": {"labels": [p["name"] for p in perf], "values": [_f(p["revenue"]) for p in perf]},
        },
    }
    return render(request, "pump/dashboard.html", ctx)
