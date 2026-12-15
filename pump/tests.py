from datetime import date, datetime, time
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.test import TestCase
from django.urls import reverse

from accounts.models import EmployeeProfile
from pump import models as m

User = get_user_model()


class Base(TestCase):
    @classmethod
    def setUpTestData(cls):
        for r in ("Admin", "Manager", "Cashier", "Attendant"):
            Group.objects.create(name=r)
        cls.b1 = m.Branch.objects.create(branch_name="Alpha", address="a", city="Mumbai", state="MH")
        cls.b2 = m.Branch.objects.create(branch_name="Beta", address="b", city="Pune", state="MH")
        cls.petrol = m.FuelType.objects.create(fuel_name="Petrol")
        cls.diesel = m.FuelType.objects.create(fuel_name="Diesel")
        cls.t1 = m.FuelTank.objects.create(branch=cls.b1, fuel_type=cls.petrol, tank_number="A-P1",
                                           capacity=1000, current_stock=800)
        cls.t1d = m.FuelTank.objects.create(branch=cls.b1, fuel_type=cls.diesel, tank_number="A-D1",
                                            capacity=1000, current_stock=100)   # 10% -> critical
        cls.t2 = m.FuelTank.objects.create(branch=cls.b2, fuel_type=cls.petrol, tank_number="B-P1",
                                           capacity=1000, current_stock=500)
        cls.p1 = m.FuelPump.objects.create(branch=cls.b1, tank=cls.t1, pump_number="A-PUMP1", pump_status="Active")
        cls.p2 = m.FuelPump.objects.create(branch=cls.b2, tank=cls.t2, pump_number="B-PUMP1", pump_status="Active")
        cls.p_off = m.FuelPump.objects.create(branch=cls.b1, tank=cls.t1d, pump_number="A-PUMP2",
                                              pump_status="Inactive")
        m.FuelPrice.objects.create(fuel_type=cls.petrol, price=Decimal("100.00"), effective_date=date(2026, 1, 1))
        cls.sup = m.Supplier.objects.create(supplier_name="IOC")
        cls.e_mgr = m.Employee.objects.create(branch=cls.b1, employee_name="Mgr", designation="Manager")
        cls.e_att = m.Employee.objects.create(branch=cls.b1, employee_name="Att", designation="Fuel Attendant")
        cls.e_csh = m.Employee.objects.create(branch=cls.b1, employee_name="Csh", designation="Cashier")
        cls.e_other = m.Employee.objects.create(branch=cls.b2, employee_name="Other", designation="Manager")
        cls.users = {}
        for name, role, emp in [("admin", "Admin", None), ("mgr", "Manager", cls.e_mgr),
                                ("csh", "Cashier", cls.e_csh), ("att", "Attendant", cls.e_att)]:
            u = User.objects.create_user(name, password="pw-12345-x")
            u.groups.add(Group.objects.get(name=role))
            EmployeeProfile.objects.create(user=u, employee=emp)
            cls.users[name] = u

    def login(self, name):
        self.client.force_login(self.users[name])


class PermissionTests(Base):
    def test_anonymous_redirected_to_login(self):
        r = self.client.get(reverse("dashboard"))
        self.assertRedirects(r, "/login/?next=/")

    def test_role_matrix(self):
        expect = {  # url -> roles allowed
            reverse("dashboard"): {"admin", "mgr", "csh", "att"},
            reverse("crud_list", args=["sales"]): {"admin", "mgr", "csh", "att"},
            reverse("crud_list", args=["customers"]): {"admin", "mgr", "csh"},
            reverse("crud_list", args=["branches"]): {"admin", "mgr"},
            reverse("crud_list", args=["employees"]): {"admin", "mgr"},
            reverse("crud_list", args=["purchases"]): {"admin", "mgr"},
            reverse("crud_list", args=["expenses"]): {"admin", "mgr"},
            reverse("reports_index"): {"admin", "mgr"},
            reverse("user_list"): {"admin"},
            reverse("purchase_create"): {"admin", "mgr"},
            reverse("sale_create"): {"admin", "mgr", "csh", "att"},
        }
        for url, allowed in expect.items():
            for user in ("admin", "mgr", "csh", "att"):
                self.login(user)
                code = self.client.get(url).status_code
                self.assertEqual(code, 200 if user in allowed else 403, f"{user} -> {url} gave {code}")

    def test_every_list_page_renders_for_admin(self):
        from pump.registry import REGISTRY
        self.login("admin")
        for key in REGISTRY:
            self.assertEqual(self.client.get(reverse("crud_list", args=[key])).status_code, 200, key)

    def test_manager_sees_only_own_branch(self):
        self.login("mgr")
        html = self.client.get(reverse("crud_list", args=["tanks"])).content.decode()
        self.assertIn("A-P1", html)
        self.assertNotIn("B-P1", html)
        self.assertEqual(self.client.get(reverse("crud_detail", args=["tanks", self.t2.pk])).status_code, 404)
        self.assertEqual(self.client.get(reverse("crud_detail", args=["branches", self.b2.pk])).status_code, 404)

    def test_cashier_cannot_edit_pump(self):
        self.login("csh")
        self.assertEqual(self.client.get(reverse("crud_edit", args=["pumps", self.p1.pk])).status_code, 403)


class SaleTests(Base):
    def post_sale(self, user="csh", **over):
        self.login(user)
        data = {"branch": self.b1.pk, "pump": self.p1.pk, "quantity": "20", "payment_method": "UPI",
                "transaction_reference": "UPI-1", "employee": self.e_att.pk}
        data.update(over)
        return self.client.post(reverse("sale_create"), data)

    def test_sale_writes_three_tables_and_reduces_stock(self):
        r = self.post_sale()
        sale = m.FuelSale.objects.get()
        self.assertRedirects(r, reverse("crud_detail", args=["sales", sale.pk]))
        self.assertEqual(sale.total_amount, Decimal("2000.00"))
        item = m.SaleDetail.objects.get(sale=sale)
        self.assertEqual((item.quantity, item.unit_price, item.fuel_type), (Decimal("20.00"), Decimal("100.00"), self.petrol))
        pay = m.Payment.objects.get(sale=sale)
        self.assertEqual((pay.payment_method, pay.amount), ("UPI", Decimal("2000.00")))
        self.t1.refresh_from_db()
        self.assertEqual(self.t1.current_stock, Decimal("780.00"))

    def test_sale_rejected_when_not_enough_stock(self):
        r = self.post_sale(quantity="5000")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(m.FuelSale.objects.count(), 0)
        self.t1.refresh_from_db()
        self.assertEqual(self.t1.current_stock, Decimal("800.00"))

    def test_sale_rejected_for_inactive_pump(self):
        m.FuelPrice.objects.create(fuel_type=self.diesel, price=Decimal("90"), effective_date=date(2026, 1, 1))
        r = self.post_sale(pump=self.p_off.pk, quantity="5")
        self.assertEqual(m.FuelSale.objects.count(), 0)
        self.assertContains(r, "cannot dispense")

    def test_pump_must_belong_to_branch(self):
        self.post_sale(pump=self.p2.pk)           # branch 2 pump, branch 1 selected
        self.assertEqual(m.FuelSale.objects.count(), 0)

    def test_cashier_cannot_sell_on_other_branch(self):
        self.post_sale(branch=self.b2.pk, pump=self.p2.pk, employee="")
        self.assertEqual(m.FuelSale.objects.count(), 0)

    def test_attendant_is_recorded_as_seller_and_sees_only_own_sales(self):
        self.post_sale(user="att", employee="")
        self.assertEqual(m.FuelSale.objects.get().employee, self.e_att)
        other = m.FuelSale.objects.create(branch=self.b1, employee=self.e_mgr, pump=self.p1,
                                          sale_date=datetime(2026, 1, 1, 9), total_amount=1)
        self.login("att")
        html = self.client.get(reverse("crud_list", args=["sales"])).content.decode()
        self.assertEqual(self.client.get(reverse("crud_detail", args=["sales", other.pk])).status_code, 404)
        self.assertIn("1 record", html)

    def test_sale_cannot_be_edited_or_deleted(self):
        self.post_sale()
        sale = m.FuelSale.objects.get()
        self.login("admin")
        self.assertEqual(self.client.get(reverse("crud_edit", args=["sales", sale.pk])).status_code, 403)
        self.assertEqual(self.client.post(reverse("crud_delete", args=["sales", sale.pk])).status_code, 403)

    def test_receipt_page_renders(self):
        self.post_sale()
        sale = m.FuelSale.objects.get()
        self.assertContains(self.client.get(reverse("crud_detail", args=["sales", sale.pk])), "UPI-1")


class PurchaseTests(Base):
    def data(self, **over):
        d = {"branch": self.b1.pk, "supplier": self.sup.pk, "purchase_date": "2026-12-01", "invoice_number": "INV-1",
             "lines-TOTAL_FORMS": "3", "lines-INITIAL_FORMS": "0", "lines-MIN_NUM_FORMS": "0",
             "lines-MAX_NUM_FORMS": "1000",
             "lines-0-tank": self.t1.pk, "lines-0-quantity": "100", "lines-0-unit_price": "90",
             "lines-1-tank": self.t1d.pk, "lines-1-quantity": "50", "lines-1-unit_price": "80",
             "lines-2-tank": "", "lines-2-quantity": "", "lines-2-unit_price": ""}
        d.update(over)
        return d

    def test_purchase_increases_stock_and_totals(self):
        self.login("mgr")
        self.client.post(reverse("purchase_create"), self.data())
        p = m.FuelPurchase.objects.get()
        self.assertEqual(p.total_amount, Decimal("13000.00"))
        self.assertEqual(p.items.count(), 2)
        self.t1.refresh_from_db(); self.t1d.refresh_from_db()
        self.assertEqual(self.t1.current_stock, Decimal("900.00"))
        self.assertEqual(self.t1d.current_stock, Decimal("150.00"))

    def test_purchase_rejected_over_capacity_and_nothing_saved(self):
        self.login("mgr")
        self.client.post(reverse("purchase_create"), self.data(**{"lines-0-quantity": "500"}))
        self.assertEqual(m.FuelPurchase.objects.count(), 0)
        self.t1.refresh_from_db()
        self.assertEqual(self.t1.current_stock, Decimal("800.00"))

    def test_duplicate_invoice_rejected(self):
        self.login("mgr")
        self.client.post(reverse("purchase_create"), self.data())
        self.client.post(reverse("purchase_create"), self.data())
        self.assertEqual(m.FuelPurchase.objects.count(), 1)

    def test_incomplete_line_rejected(self):
        self.login("mgr")
        self.client.post(reverse("purchase_create"), self.data(**{"lines-0-unit_price": ""}))
        self.assertEqual(m.FuelPurchase.objects.count(), 0)


class CrudTests(Base):
    def test_create_edit_delete_customer(self):
        self.login("csh")
        r = self.client.post(reverse("crud_create", args=["customers"]),
                             {"customer_name": "Asha", "phone": "99", "email": "", "address": ""})
        c = m.Customer.objects.get()
        self.assertRedirects(r, reverse("crud_detail", args=["customers", c.pk]))
        self.client.post(reverse("crud_edit", args=["customers", c.pk]),
                         {"customer_name": "Asha K", "phone": "99", "email": "", "address": ""})
        c.refresh_from_db()
        self.assertEqual(c.customer_name, "Asha K")
        self.assertEqual(self.client.post(reverse("crud_delete", args=["customers", c.pk])).status_code, 403)  # cashier cannot delete
        self.login("mgr")
        self.client.post(reverse("crud_delete", args=["customers", c.pk]))
        self.assertEqual(m.Customer.objects.count(), 0)

    def test_cannot_delete_branch_that_has_records(self):
        self.login("admin")
        self.client.post(reverse("crud_delete", args=["branches", self.b1.pk]))
        self.assertTrue(m.Branch.objects.filter(pk=self.b1.pk).exists())

    def test_manager_cannot_create_employee_in_other_branch(self):
        self.login("mgr")
        r = self.client.post(reverse("crud_create", args=["employees"]),
                             {"employee_name": "X", "branch": self.b2.pk, "designation": "Cashier"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(m.Employee.objects.filter(employee_name="X").exists())

    def test_pump_tank_must_match_branch(self):
        self.login("admin")
        r = self.client.post(reverse("crud_create", args=["pumps"]),
                             {"branch": self.b1.pk, "tank": self.t2.pk, "pump_number": "Z1", "pump_status": "Active"})
        self.assertEqual(r.status_code, 200)
        self.assertFalse(m.FuelPump.objects.filter(pump_number="Z1").exists())

    def test_search_and_filter(self):
        self.login("admin")
        html = self.client.get(reverse("crud_list", args=["tanks"]), {"q": "A-D1"}).content.decode()
        self.assertIn("A-D1", html); self.assertNotIn("B-P1", html)
        html = self.client.get(reverse("crud_list", args=["tanks"]), {"f_branch": self.b2.pk}).content.decode()
        self.assertIn("B-P1", html); self.assertNotIn("A-P1", html)

    def test_admin_can_manage_users(self):
        self.login("admin")
        r = self.client.post(reverse("user_create"), {"username": "newcsh", "role": "Cashier",
                             "employee": self.e_csh.pk, "password": "Str0ng-pass-99", "is_active": "on"})
        self.assertRedirects(r, reverse("user_list"))
        u = User.objects.get(username="newcsh")
        self.assertTrue(u.check_password("Str0ng-pass-99"))
        self.assertEqual(list(u.groups.values_list("name", flat=True)), ["Cashier"])


class DashboardReportTests(Base):
    def setUp(self):
        self.login("admin")
        for i, (pump, emp, amt) in enumerate([(self.p1, self.e_att, 2000), (self.p2, self.e_other, 1500)]):
            s = m.FuelSale.objects.create(branch=pump.branch, employee=emp, pump=pump,
                                          sale_date=datetime(2026, 12, 1 + i, 10), total_amount=amt)
            m.SaleDetail.objects.create(sale=s, fuel_type=self.petrol, quantity=amt / 100, unit_price=100, total_price=amt)
            m.Payment.objects.create(sale=s, payment_method="Cash", amount=amt, payment_date=s.sale_date)
        m.Expense.objects.create(branch=self.b1, expense_category="Rent", amount=300, expense_date=date(2026, 12, 2))

    def test_dashboard_numbers_and_low_stock(self):
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.context["total_rev"], Decimal("3500.00"))
        self.assertEqual([t.tank_number for t in r.context["low"]], ["A-D1"])      # 10% < 15%
        self.assertEqual(len(r.context["perf"]), 2)

    def test_manager_dashboard_is_branch_scoped(self):
        self.login("mgr")
        r = self.client.get(reverse("dashboard"))
        self.assertEqual(r.context["total_rev"], Decimal("2000.00"))

    def test_all_reports_render_and_export(self):
        from pump.reports import REPORTS
        for name in REPORTS:
            url = reverse("report_view", args=[name])
            self.assertEqual(self.client.get(url, {"from": "2026-12-01", "to": "2026-12-31"}).status_code, 200, name)
            r = self.client.get(url, {"from": "2026-12-01", "to": "2026-12-31", "export": "csv"})
            self.assertEqual(r["Content-Type"], "text/csv", name)

    def test_profit_report_math(self):
        r = self.client.get(reverse("report_view", args=["profit"]), {"from": "2026-12-01", "to": "2026-12-31"})
        summary = {label: v for label, v, _ in r.context["data"]["summary"]}
        self.assertEqual(summary["Revenue"], Decimal("3500.00"))
        self.assertEqual(summary["Net profit"], Decimal("3200.00"))

    def test_branch_comparison(self):
        r = self.client.get(reverse("report_view", args=["branches"]), {"from": "2026-12-01", "to": "2026-12-31"})
        rows = {x["branch"]: x for x in r.context["data"]["rows"]}
        self.assertEqual(rows["Alpha"]["profit"], Decimal("1700.00"))
        self.assertEqual(rows["Beta"]["revenue"], Decimal("1500.00"))
