# PetroPulse — Petrol Pump Management System

A dark-themed, role-based web app (Django + MySQL + Bootstrap 5 + Chart.js) built on the existing
`petrol_pump_management` MySQL database (15 tables, `petrol_pump_management.sql`).

## Features
- **Dashboard** — revenue, daily/monthly sales, fuel stock, employees, branch performance, charts, recent transactions, low-stock alerts
- **Modules (full CRUD, search, filters, pagination)** — branches, fuel tanks, pumps, fuel types, fuel prices, customers, employees, shifts, suppliers, expenses, maintenance
- **Sales** — pick a pump → fuel & price fill in → saves `fuel_sales` + `sale_details` + `payments` and reduces tank stock in one transaction; printable receipt
- **Purchases** — multi-line supplier invoice → saves `fuel_purchases` + `purchase_details` and increases tank stock
- **Reports** — daily, monthly, revenue, fuel consumption, branch comparison, profit & expenses (filters + CSV export)
- **Roles** — Admin (all) · Manager (own branch) · Cashier (sales, payments, customers) · Fuel Attendant (own sales)

Your 15 tables are mapped with `managed = False` — Django never creates, alters or drops them.
Django only adds its own login tables, `accounts_employeeprofile` and `fuel_prices`.

## Setup (Windows / PowerShell)
```powershell
git clone https://github.com/dhiruchougule/petrol-pump-management-system.git
cd petrol-pump-management-system
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env        # then edit .env: set SECRET_KEY and DB_PASSWORD
python manage.py migrate
python manage.py seed_demo_users
python manage.py runserver
```
Open http://127.0.0.1:8000 .

Demo logins (password `Pump@12345` — **change before real use**): `admin`, `manager`, `cashier`, `attendant`.

Generate a secret key: `python -c "from django.core.management.utils import get_random_secret_key as g; print(g())"`

## Try it without MySQL
```powershell
python scripts/mysql_to_sqlite.py petrol_pump_management.sql demo.sqlite3
# in .env set DB_ENGINE=sqlite
python manage.py migrate
python manage.py seed_demo_users
```

## Tests
`python manage.py test` — 28 tests (permissions, branch scoping, sale/purchase transactions, reports). Runs on a temporary database.

## Project layout
```
config/      settings, urls, test runner
accounts/    login, roles (Django Groups), user management, EmployeeProfile
pump/        models (15 existing tables + FuelPrice), registry.py (CRUD config), crud_views.py,
             transactions.py (sale/purchase), dashboard.py, reports.py
templates/   base layout + crud/ pump/ reports/ accounts/
static/      theme.css, app.js, charts.js, vendor/ (Bootstrap, Chart.js, icons — bundled, works offline)
```
To add a new simple module, add one `Spec(...)` to `pump/registry.py`.

## Notes
- `USE_TZ = False` on purpose: existing DATETIME columns hold local times.
- Net profit = sales − fuel purchases − expenses − maintenance (cash view).
- Sales, purchases and payment amounts are not editable/deletable, to keep stock and books consistent.
