"""Seed fuel_prices from the latest unit price already used in sale_details.

Django's migration state ignores relations on unmanaged models, so this reads
the existing table with plain SQL.
"""
from datetime import date

from django.db import migrations


def seed_prices(apps, schema_editor):
    conn = schema_editor.connection
    if "sale_details" not in conn.introspection.table_names():
        return
    FuelPrice = apps.get_model("pump", "FuelPrice")
    with conn.cursor() as cur:
        cur.execute("SELECT fuel_type_id, unit_price FROM sale_details ORDER BY sale_detail_id")
        latest = {}
        for fuel_type_id, unit_price in cur.fetchall():
            latest[fuel_type_id] = unit_price  # last row wins
    for fuel_type_id, price in latest.items():
        if not FuelPrice.objects.filter(fuel_type_id=fuel_type_id).exists():
            FuelPrice.objects.create(fuel_type_id=fuel_type_id, price=price, effective_date=date(2026, 1, 1))


class Migration(migrations.Migration):
    dependencies = [("pump", "0001_initial")]
    operations = [migrations.RunPython(seed_prices, migrations.RunPython.noop)]
