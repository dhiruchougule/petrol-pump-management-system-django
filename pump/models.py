"""
Models for the petrol pump system.

The 15 tables that already exist in MySQL are mapped with ``managed = False``:
Django READS and WRITES them but never creates, alters or drops them.
``FuelPrice`` is the only new table owned by Django (the database has no
price column anywhere).
"""
from datetime import date
from decimal import Decimal

from django.db import models

PUMP_STATUS = [("Active", "Active"), ("Inactive", "Inactive"), ("Under Maintenance", "Under Maintenance")]
PAYMENT_METHODS = [
    ("Cash", "Cash"),
    ("UPI", "UPI"),
    ("Debit Card", "Debit Card"),
    ("Credit Card", "Credit Card"),
    ("Net Banking", "Net Banking"),
    ("Other", "Other"),
]
MAINT_STATUS = [("Pending", "Pending"), ("In Progress", "In Progress"), ("Completed", "Completed")]
DESIGNATIONS = [("Manager", "Manager"), ("Cashier", "Cashier"), ("Fuel Attendant", "Fuel Attendant")]

LOW_STOCK_WARN = Decimal("25")   # % of capacity -> warning
LOW_STOCK_CRIT = Decimal("15")   # % of capacity -> critical


class Branch(models.Model):
    branch_id = models.AutoField(primary_key=True)
    branch_name = models.CharField(max_length=100)
    address = models.CharField(max_length=255)
    city = models.CharField(max_length=50)
    state = models.CharField(max_length=50)
    contact_number = models.CharField(max_length=15, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "branches"
        ordering = ["branch_name"]

    def __str__(self):
        return self.branch_name


class Customer(models.Model):
    customer_id = models.AutoField(primary_key=True)
    customer_name = models.CharField(max_length=100)
    phone = models.CharField(max_length=15, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "customers"
        ordering = ["customer_name"]

    def __str__(self):
        return self.customer_name


class Employee(models.Model):
    employee_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="employees")
    employee_name = models.CharField(max_length=100)
    designation = models.CharField(max_length=50, blank=True, null=True, choices=DESIGNATIONS)
    phone = models.CharField(max_length=15, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    salary = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    hire_date = models.DateField(blank=True, null=True)

    class Meta:
        managed = False
        db_table = "employees"
        ordering = ["employee_name"]

    def __str__(self):
        return self.employee_name


class FuelType(models.Model):
    fuel_type_id = models.AutoField(primary_key=True)
    fuel_name = models.CharField(max_length=50, unique=True)
    description = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "fuel_types"
        ordering = ["fuel_type_id"]

    def __str__(self):
        return self.fuel_name


class Supplier(models.Model):
    supplier_id = models.AutoField(primary_key=True)
    supplier_name = models.CharField(max_length=100)
    contact_person = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    email = models.CharField(max_length=100, blank=True, null=True)
    address = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "suppliers"
        ordering = ["supplier_name"]

    def __str__(self):
        return self.supplier_name


class FuelTank(models.Model):
    tank_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="tanks")
    fuel_type = models.ForeignKey(FuelType, models.DO_NOTHING, db_column="fuel_type_id", related_name="tanks")
    tank_number = models.CharField(max_length=20)
    capacity = models.DecimalField(max_digits=12, decimal_places=2)
    current_stock = models.DecimalField(max_digits=12, decimal_places=2, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "fuel_tanks"
        ordering = ["branch_id", "tank_number"]

    def __str__(self):
        return f"{self.tank_number} ({self.fuel_type})"

    @property
    def stock(self):
        return self.current_stock or Decimal("0")

    @property
    def percent_full(self):
        if not self.capacity:
            return Decimal("0")
        return (self.stock / self.capacity * 100).quantize(Decimal("0.1"))

    @property
    def stock_level(self):
        pct = self.percent_full
        if pct < LOW_STOCK_CRIT:
            return "critical"
        if pct < LOW_STOCK_WARN:
            return "warning"
        return "ok"


class FuelPump(models.Model):
    pump_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="pumps")
    tank = models.ForeignKey(FuelTank, models.DO_NOTHING, db_column="tank_id", related_name="pumps")
    pump_number = models.CharField(max_length=20)
    pump_status = models.CharField(max_length=30, blank=True, null=True, default="Active", choices=PUMP_STATUS)

    class Meta:
        managed = False
        db_table = "fuel_pumps"
        ordering = ["branch_id", "pump_number"]

    def __str__(self):
        return self.pump_number

    @property
    def fuel_type(self):
        return self.tank.fuel_type


class Shift(models.Model):
    shift_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="shifts")
    employee = models.ForeignKey(Employee, models.DO_NOTHING, db_column="employee_id", related_name="shifts")
    shift_date = models.DateField()
    start_time = models.TimeField()
    end_time = models.TimeField()

    class Meta:
        managed = False
        db_table = "shifts"
        ordering = ["-shift_date", "start_time"]

    def __str__(self):
        return f"{self.employee} {self.shift_date:%d %b} {self.start_time:%H:%M}-{self.end_time:%H:%M}"

    @property
    def sales_total(self):
        return self.sales.aggregate(t=models.Sum("total_amount"))["t"] or Decimal("0")


class FuelPurchase(models.Model):
    purchase_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="purchases")
    supplier = models.ForeignKey(Supplier, models.DO_NOTHING, db_column="supplier_id", related_name="purchases")
    employee = models.ForeignKey(
        Employee, models.DO_NOTHING, db_column="employee_id", blank=True, null=True, related_name="purchases"
    )
    purchase_date = models.DateField()
    invoice_number = models.CharField(max_length=50, blank=True, null=True)
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        managed = False
        db_table = "fuel_purchases"
        ordering = ["-purchase_date", "-purchase_id"]

    def __str__(self):
        return self.invoice_number or f"Purchase #{self.pk}"


class PurchaseDetail(models.Model):
    purchase_detail_id = models.AutoField(primary_key=True)
    purchase = models.ForeignKey(FuelPurchase, models.DO_NOTHING, db_column="purchase_id", related_name="items")
    fuel_type = models.ForeignKey(FuelType, models.DO_NOTHING, db_column="fuel_type_id", related_name="purchase_items")
    tank = models.ForeignKey(FuelTank, models.DO_NOTHING, db_column="tank_id", related_name="purchase_items")
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        managed = False
        db_table = "purchase_details"


class FuelSale(models.Model):
    sale_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="sales")
    customer = models.ForeignKey(
        Customer, models.DO_NOTHING, db_column="customer_id", blank=True, null=True, related_name="sales"
    )
    employee = models.ForeignKey(
        Employee, models.DO_NOTHING, db_column="employee_id", blank=True, null=True, related_name="sales"
    )
    pump = models.ForeignKey(FuelPump, models.DO_NOTHING, db_column="pump_id", related_name="sales")
    shift = models.ForeignKey(
        Shift, models.DO_NOTHING, db_column="shift_id", blank=True, null=True, related_name="sales"
    )
    sale_date = models.DateTimeField()
    total_amount = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        managed = False
        db_table = "fuel_sales"
        ordering = ["-sale_date", "-sale_id"]

    def __str__(self):
        return f"Sale #{self.pk}"

    @property
    def payment_method(self):
        p = self.payments.first()
        return p.payment_method if p else "—"


class SaleDetail(models.Model):
    sale_detail_id = models.AutoField(primary_key=True)
    sale = models.ForeignKey(FuelSale, models.DO_NOTHING, db_column="sale_id", related_name="items")
    fuel_type = models.ForeignKey(FuelType, models.DO_NOTHING, db_column="fuel_type_id", related_name="sale_items")
    quantity = models.DecimalField(max_digits=12, decimal_places=2)
    unit_price = models.DecimalField(max_digits=10, decimal_places=2)
    total_price = models.DecimalField(max_digits=12, decimal_places=2)

    class Meta:
        managed = False
        db_table = "sale_details"


class Payment(models.Model):
    payment_id = models.AutoField(primary_key=True)
    sale = models.ForeignKey(FuelSale, models.DO_NOTHING, db_column="sale_id", related_name="payments")
    payment_method = models.CharField(max_length=30, choices=PAYMENT_METHODS)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    payment_date = models.DateTimeField()
    transaction_reference = models.CharField(max_length=100, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "payments"
        ordering = ["-payment_date", "-payment_id"]

    def __str__(self):
        return f"Payment #{self.pk}"


class Maintenance(models.Model):
    maintenance_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="maintenance_records")
    pump = models.ForeignKey(
        FuelPump, models.DO_NOTHING, db_column="pump_id", blank=True, null=True, related_name="maintenance_records"
    )
    employee = models.ForeignKey(
        Employee, models.DO_NOTHING, db_column="employee_id", blank=True, null=True, related_name="maintenance_records"
    )
    maintenance_date = models.DateField()
    maintenance_type = models.CharField(max_length=100, blank=True, null=True)
    description = models.CharField(max_length=255, blank=True, null=True)
    cost = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    maintenance_status = models.CharField(max_length=30, blank=True, null=True, choices=MAINT_STATUS)

    class Meta:
        managed = False
        db_table = "maintenance"
        ordering = ["-maintenance_date", "-maintenance_id"]

    def __str__(self):
        return f"{self.maintenance_type or 'Maintenance'} #{self.pk}"


class Expense(models.Model):
    expense_id = models.AutoField(primary_key=True)
    branch = models.ForeignKey(Branch, models.DO_NOTHING, db_column="branch_id", related_name="expenses")
    employee = models.ForeignKey(
        Employee, models.DO_NOTHING, db_column="employee_id", blank=True, null=True, related_name="expenses"
    )
    expense_category = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=12, decimal_places=2)
    expense_date = models.DateField()
    description = models.CharField(max_length=255, blank=True, null=True)

    class Meta:
        managed = False
        db_table = "expenses"
        ordering = ["-expense_date", "-expense_id"]

    def __str__(self):
        return f"{self.expense_category} #{self.pk}"


# ---------------------------------------------------------------------------
# The ONLY table Django creates (managed): fuel prices.
# ---------------------------------------------------------------------------
class FuelPrice(models.Model):
    fuel_type = models.ForeignKey(FuelType, on_delete=models.CASCADE, db_constraint=False, related_name="prices")
    price = models.DecimalField("Price per litre/kg", max_digits=10, decimal_places=2)
    effective_date = models.DateField(default=date.today)

    class Meta:
        db_table = "fuel_prices"
        ordering = ["-effective_date", "-id"]

    def __str__(self):
        return f"{self.fuel_type} @ {self.price} from {self.effective_date}"

    @classmethod
    def current_for(cls, fuel_type, on=None):
        """Latest price effective on/before ``on``; falls back to the last sale price."""
        on = on or date.today()
        row = cls.objects.filter(fuel_type=fuel_type, effective_date__lte=on).first()
        if row:
            return row.price
        last = SaleDetail.objects.filter(fuel_type=fuel_type).order_by("-sale_detail_id").first()
        return last.unit_price if last else None
