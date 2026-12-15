"""
Reports & analytics. Every report returns the same shape so ONE template can
show any of them (summary cards, a chart, a table) and export it to CSV:

    {"title", "description", "summary": [(label, value, kind)], "columns": [(label, key, kind)],
     "rows": [dict], "chart": {"type", "labels", "datasets": [{"label", "data"}]}}
"""
import csv
from datetime import date, datetime, timedelta
from decimal import Decimal

from django.db.models import Count, F, Max, Sum
from django.db.models.functions import TruncDate
from django.http import HttpResponse
from django.shortcuts import render
from django.utils import timezone

from .access import role_required, scope_queryset
from .models import Branch, Expense, FuelPurchase, FuelSale, Maintenance, PurchaseDetail, SaleDetail, FuelTank, Payment

Z = Decimal("0")


def _d(x):
    return x.date() if isinstance(x, datetime) else x


def _filters(request):
    user = request.user
    sales = scope_queryset(FuelSale.objects.all(), user, "branch")
    latest = sales.aggregate(d=Max("sale_date"))["d"]
    ref = _d(latest) if latest else timezone.now().date()
    try:
        d_from = date.fromisoformat(request.GET.get("from", ""))
    except ValueError:
        d_from = ref.replace(day=1)
    try:
        d_to = date.fromisoformat(request.GET.get("to", ""))
    except ValueError:
        d_to = ref
    branches = scope_queryset(Branch.objects.all(), user, "pk")
    bid = request.GET.get("branch", "")
    branch = branches.filter(pk=bid).first() if bid.isdigit() else None
    return d_from, d_to, branch, branches


def _scope(user, branch, d_from, d_to):
    """Scoped, date-filtered querysets for each source table."""
    def b(qs, lookup="branch"):
        qs = scope_queryset(qs, user, lookup)
        return qs.filter(**{lookup: branch}) if branch else qs
    return {
        "sales": b(FuelSale.objects.all()).filter(sale_date__date__range=(d_from, d_to)),
        "purchases": b(FuelPurchase.objects.all()).filter(purchase_date__range=(d_from, d_to)),
        "expenses": b(Expense.objects.all()).filter(expense_date__range=(d_from, d_to)),
        "maintenance": b(Maintenance.objects.all()).filter(maintenance_date__range=(d_from, d_to)),
        "sale_items": b(SaleDetail.objects.all(), "sale__branch").filter(sale__sale_date__date__range=(d_from, d_to)),
        "purchase_items": b(PurchaseDetail.objects.all(), "purchase__branch").filter(
            purchase__purchase_date__range=(d_from, d_to)),
    }


def _sum(qs, field):
    return qs.aggregate(t=Sum(field))["t"] or Z


# ---- individual reports ------------------------------------------------------
def daily(q):
    rows = {}
    for r in q["sales"].annotate(d=TruncDate("sale_date")).values("d").annotate(rev=Sum("total_amount"), n=Count("pk")):
        rows[_d(r["d"])] = {"date": _d(r["d"]), "sales": r["n"], "revenue": r["rev"], "litres": Z}
    for r in q["sale_items"].annotate(d=TruncDate("sale__sale_date")).values("d").annotate(l=Sum("quantity")):
        rows.setdefault(_d(r["d"]), {"date": _d(r["d"]), "sales": 0, "revenue": Z})["litres"] = r["l"]
    data = [rows[k] for k in sorted(rows)]
    return {
        "title": "Daily Sales Report", "description": "Sales count, fuel volume and revenue for each day.",
        "summary": [("Revenue", sum((r["revenue"] for r in data), Z), "money"),
                    ("Transactions", sum(r["sales"] for r in data), "int"),
                    ("Fuel sold (L)", sum((r.get("litres", Z) for r in data), Z), "qty")],
        "columns": [("Date", "date", "date"), ("Sales", "sales", "int"), ("Litres", "litres", "qty"),
                    ("Revenue", "revenue", "money")],
        "rows": data,
        "chart": {"type": "bar", "labels": [r["date"].strftime("%d %b") for r in data],
                  "datasets": [{"label": "Revenue (₹)", "data": [float(r["revenue"]) for r in data]}]},
    }


def monthly(q):
    months = {}

    def put(qs, field, key, datefield, kind="date"):
        for r in qs.values(datefield).annotate(t=Sum(field)):
            d = _d(r[datefield])
            months.setdefault((d.year, d.month), {k: Z for k in ("revenue", "purchases", "expenses", "maintenance")})
            months[(d.year, d.month)][key] += r["t"] or Z

    put(q["sales"].annotate(d=TruncDate("sale_date")), "total_amount", "revenue", "d")
    put(q["purchases"], "total_amount", "purchases", "purchase_date")
    put(q["expenses"], "amount", "expenses", "expense_date")
    put(q["maintenance"], "cost", "maintenance", "maintenance_date")
    data = []
    for (y, mth) in sorted(months):
        r = months[(y, mth)]
        data.append({"month": date(y, mth, 1).strftime("%B %Y"), **r,
                     "profit": r["revenue"] - r["purchases"] - r["expenses"] - r["maintenance"]})
    return {
        "title": "Monthly Report", "description": "Revenue against purchases, expenses and maintenance per month.",
        "summary": [("Revenue", sum((r["revenue"] for r in data), Z), "money"),
                    ("Net profit", sum((r["profit"] for r in data), Z), "money")],
        "columns": [("Month", "month", "text"), ("Revenue", "revenue", "money"), ("Purchases", "purchases", "money"),
                    ("Expenses", "expenses", "money"), ("Maintenance", "maintenance", "money"),
                    ("Net profit", "profit", "money")],
        "rows": data,
        "chart": {"type": "bar", "labels": [r["month"] for r in data], "datasets": [
            {"label": "Revenue", "data": [float(r["revenue"]) for r in data]},
            {"label": "Purchases", "data": [float(r["purchases"]) for r in data]},
            {"label": "Expenses + maintenance", "data": [float(r["expenses"] + r["maintenance"]) for r in data]}]},
    }


def revenue(q):
    by_fuel = {r["n"]: r for r in q["sale_items"].values(n=F("fuel_type__fuel_name"))
               .annotate(rev=Sum("total_price"), l=Sum("quantity"))}
    pay = list(Payment.objects.filter(sale__in=q["sales"]).values(m=F("payment_method"))
               .annotate(t=Sum("amount"), c=Count("pk")).order_by("-t"))
    total = sum((r["t"] for r in pay), Z) or Z
    rows = [{"method": r["m"], "count": r["c"], "amount": r["t"],
             "share": (r["t"] / total * 100) if total else Z} for r in pay]
    return {
        "title": "Revenue Report", "description": "Revenue split by payment method, with fuel-wise totals above.",
        "summary": [(f"{n} revenue", v["rev"], "money") for n, v in by_fuel.items()] + [("Total", total, "money")],
        "columns": [("Payment method", "method", "badge"), ("Payments", "count", "int"), ("Amount", "amount", "money"),
                    ("Share %", "share", "pct1")],
        "rows": rows,
        "chart": {"type": "doughnut", "labels": [r["method"] for r in rows],
                  "datasets": [{"label": "Revenue", "data": [float(r["amount"]) for r in rows]}]},
    }


def fuel(q):
    sold = {r["n"]: r["l"] for r in q["sale_items"].values(n=F("fuel_type__fuel_name")).annotate(l=Sum("quantity"))}
    bought = {r["n"]: r["l"] for r in q["purchase_items"].values(n=F("fuel_type__fuel_name")).annotate(l=Sum("quantity"))}
    names = sorted(set(sold) | set(bought))
    rows = [{"fuel": n, "sold": sold.get(n, Z), "bought": bought.get(n, Z),
             "net": bought.get(n, Z) - sold.get(n, Z)} for n in names]
    return {
        "title": "Fuel Consumption Report", "description": "Litres sold versus litres purchased in the period.",
        "summary": [("Litres sold", sum((r["sold"] for r in rows), Z), "qty"),
                    ("Litres purchased", sum((r["bought"] for r in rows), Z), "qty")],
        "columns": [("Fuel", "fuel", "badge"), ("Sold (L)", "sold", "qty"), ("Purchased (L)", "bought", "qty"),
                    ("Net stock change (L)", "net", "qty")],
        "rows": rows,
        "chart": {"type": "bar", "labels": names, "datasets": [
            {"label": "Sold", "data": [float(r["sold"]) for r in rows]},
            {"label": "Purchased", "data": [float(r["bought"]) for r in rows]}]},
    }


def branch_compare(q, branches):
    rows = []
    for b in branches:
        rev = _sum(q["sales"].filter(branch=b), "total_amount")
        pur = _sum(q["purchases"].filter(branch=b), "total_amount")
        exp = _sum(q["expenses"].filter(branch=b), "amount")
        mnt = _sum(q["maintenance"].filter(branch=b), "cost")
        lit = _sum(q["sale_items"].filter(sale__branch=b), "quantity")
        rows.append({"branch": b.branch_name, "litres": lit, "revenue": rev, "purchases": pur,
                     "expenses": exp + mnt, "profit": rev - pur - exp - mnt})
    return {
        "title": "Branch Comparison", "description": "Side-by-side performance of each branch.",
        "summary": [("Best branch (revenue)", max(rows, key=lambda r: r["revenue"])["branch"] if rows else "—", "text")],
        "columns": [("Branch", "branch", "text"), ("Litres sold", "litres", "qty"), ("Revenue", "revenue", "money"),
                    ("Purchases", "purchases", "money"), ("Expenses + maint.", "expenses", "money"),
                    ("Net profit", "profit", "money")],
        "rows": rows,
        "chart": {"type": "bar", "labels": [r["branch"] for r in rows], "datasets": [
            {"label": "Revenue", "data": [float(r["revenue"]) for r in rows]},
            {"label": "Net profit", "data": [float(r["profit"]) for r in rows]}]},
    }


def profit(q):
    rev = _sum(q["sales"], "total_amount")
    pur = _sum(q["purchases"], "total_amount")
    exp = _sum(q["expenses"], "amount")
    mnt = _sum(q["maintenance"], "cost")
    net = rev - pur - exp - mnt
    cats = list(q["expenses"].values(c=F("expense_category")).annotate(t=Sum("amount")).order_by("-t"))
    rows = [{"category": r["c"], "amount": r["t"]} for r in cats]
    if mnt:
        rows.append({"category": "Equipment maintenance", "amount": mnt})
    return {
        "title": "Profit & Expense Analysis",
        "description": "Net profit = sales − fuel purchases − operating expenses − maintenance.",
        "summary": [("Revenue", rev, "money"), ("Fuel purchases", pur, "money"), ("Expenses", exp, "money"),
                    ("Maintenance", mnt, "money"), ("Net profit", net, "money"),
                    ("Margin %", (net / rev * 100) if rev else Z, "pct1")],
        "columns": [("Expense category", "category", "text"), ("Amount", "amount", "money")],
        "rows": rows,
        "chart": {"type": "doughnut", "labels": [r["category"] for r in rows],
                  "datasets": [{"label": "Expenses", "data": [float(r["amount"]) for r in rows]}]},
    }


REPORTS = {
    "daily": ("Daily sales", "Transactions, litres and revenue per day", "bi-calendar-day"),
    "monthly": ("Monthly report", "Revenue vs costs per month", "bi-calendar-month"),
    "revenue": ("Revenue", "By payment method and fuel", "bi-cash-stack"),
    "fuel": ("Fuel consumption", "Litres sold vs purchased", "bi-fuel-pump"),
    "branches": ("Branch comparison", "Compare branch performance", "bi-buildings"),
    "profit": ("Profit & expenses", "Net profit and expense mix", "bi-pie-chart"),
}


@role_required("Admin", "Manager")
def reports_index(request):
    return render(request, "reports/index.html", {"reports": REPORTS})


@role_required("Admin", "Manager")
def report_view(request, name):
    if name not in REPORTS:
        from django.http import Http404
        raise Http404
    d_from, d_to, branch, branches = _filters(request)
    q = _scope(request.user, branch, d_from, d_to)
    data = branch_compare(q, [branch] if branch else branches) if name == "branches" else \
        {"daily": daily, "monthly": monthly, "revenue": revenue, "fuel": fuel, "profit": profit}[name](q)

    if request.GET.get("export") == "csv":
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = f'attachment; filename="{name}_{d_from}_{d_to}.csv"'
        w = csv.writer(resp)
        w.writerow([c[0] for c in data["columns"]])
        for r in data["rows"]:
            w.writerow([r[c[1]] for c in data["columns"]])
        return resp

    return render(request, "reports/report.html", {
        "name": name, "data": data, "d_from": d_from, "d_to": d_to, "branches": branches,
        "branch": branch, "reports": REPORTS, "plain": name == "fuel",
    })
