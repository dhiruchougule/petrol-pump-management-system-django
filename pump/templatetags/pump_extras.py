from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


def _indian(n: str) -> str:
    """12345678.5 -> 1,23,45,678.50 (Indian digit grouping)."""
    whole, _, frac = n.partition(".")
    neg = whole.startswith("-")
    whole = whole.lstrip("-")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        whole = ",".join(parts + [tail])
    return ("-" if neg else "") + whole + ("." + frac if frac else "")


@register.filter
def money(value, decimals=2):
    if value in (None, ""):
        return "—"
    try:
        d = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return value
    out = _indian(f"{abs(d):.{int(decimals)}f}")
    return ("-₹" if d < 0 else "₹") + out


@register.filter
def num(value, decimals=2):
    if value in (None, ""):
        return "—"
    try:
        d = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return value
    return _indian(f"{d:.{int(decimals)}f}")


@register.filter
def badge(value):
    v = str(value or "").lower()
    if v in ("active", "completed", "ok", "paid"):
        return "success"
    if v in ("pending", "warning", "in progress", "under maintenance"):
        return "warning"
    if v in ("inactive", "critical", "cancelled"):
        return "danger"
    if v in ("cash",):
        return "success"
    if v in ("upi",):
        return "info"
    if "card" in v:
        return "primary"
    return "secondary"


@register.filter
def level_class(level):
    return {"ok": "success", "warning": "warning", "critical": "danger"}.get(level, "secondary")


@register.filter
def getitem(d, key):
    try:
        return d.get(key)
    except AttributeError:
        return None


@register.filter
def pct_level(value):
    try:
        v = Decimal(value)
    except (InvalidOperation, TypeError, ValueError):
        return "secondary"
    return "danger" if v < 15 else "warning" if v < 25 else "success"
