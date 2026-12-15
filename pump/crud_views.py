"""
Generic list / detail / create / edit / delete views driven by registry.Spec.
"""
from django import forms
from django.contrib import messages
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db import models as dj_models
from django.db.models import Q
from django.forms import modelform_factory
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse

from accounts.roles import get_role

from .access import limit_form_choices, role_required, scope_queryset
from .registry import MODEL_KEYS, REGISTRY

PAGE_SIZE = 12


# --- helpers ----------------------------------------------------------------
def get_spec(key):
    spec = REGISTRY.get(key)
    if spec is None:
        raise Http404("Unknown module")
    return spec


def resolve(obj, path):
    for part in path.split("."):
        if obj is None:
            return None
        obj = getattr(obj, part)
        if callable(obj):
            obj = obj()
    return obj


def build_rows(spec, objects, columns=None, user=None):
    """Turn model objects into lightweight dict rows for the table template."""
    columns = columns or spec.columns
    rows = []
    for obj in objects:
        cells = []
        for label, path, kind in columns:
            value = resolve(obj, path)
            if kind == "text" and value is not None and not isinstance(value, (str, int, float)):
                value = str(value)
            cells.append({"value": value, "kind": kind})
        rows.append({"obj": obj, "pk": obj.pk, "cells": cells})
    return rows


def user_can(user, spec, action):
    return get_role(user) in getattr(spec, f"{action}_roles")


def scoped(spec, user):
    qs = spec.model.objects.all()
    if spec.select:
        qs = qs.select_related(*spec.select)
    return scope_queryset(qs, user, spec.branch_lookup, spec.own_lookup)


class StyledModelForm(forms.ModelForm):
    """Adds Bootstrap classes and HTML5 date/time inputs to every field."""
    validators_list = []

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            w = field.widget
            if isinstance(w, forms.Select):
                w.attrs["class"] = "form-select"
            elif isinstance(w, forms.CheckboxInput):
                w.attrs["class"] = "form-check-input"
            else:
                w.attrs["class"] = "form-control"
            if isinstance(field, forms.DateTimeField):
                field.widget = forms.DateTimeInput(
                    attrs={"type": "datetime-local", "class": "form-control"}, format="%Y-%m-%dT%H:%M")
            elif isinstance(field, forms.DateField):
                field.widget = forms.DateInput(attrs={"type": "date", "class": "form-control"}, format="%Y-%m-%d")
            elif isinstance(field, forms.TimeField):
                field.widget = forms.TimeInput(attrs={"type": "time", "class": "form-control"}, format="%H:%M")
            elif isinstance(field, forms.DecimalField):
                field.widget.attrs["step"] = "0.01"
        if user is not None:
            limit_form_choices(self, user)

    def clean(self):
        cd = super().clean()
        for check in self.validators_list:
            check(cd)
        return cd


def make_form_class(spec):
    return modelform_factory(
        spec.model, form=StyledModelForm, fields=spec.fields,
    ) if not spec.validators else type(
        "SpecForm", (modelform_factory(spec.model, form=StyledModelForm, fields=spec.fields),),
        {"validators_list": spec.validators},
    )


def blockers(obj):
    """Rows in other tables that point at ``obj`` (these block deletion)."""
    found = []
    for rel in obj._meta.related_objects:
        if rel.on_delete is not dj_models.DO_NOTHING or not (rel.one_to_many or rel.many_to_many):
            continue
        count = getattr(obj, rel.get_accessor_name()).count()
        if count:
            found.append(f"{count} {rel.related_model._meta.verbose_name_plural}")
    return found


# --- list -------------------------------------------------------------------
@role_required(*[r for r in ("Admin", "Manager", "Cashier", "Attendant")])
def crud_list(request, key):
    spec = get_spec(key)
    if get_role(request.user) not in spec.view_roles:
        return render(request, "403.html", status=403)

    qs = scoped(spec, request.user)

    q = request.GET.get("q", "").strip()
    if q and spec.search:
        cond = Q()
        for f in spec.search:
            cond |= Q(**{f"{f}__icontains": q})
        qs = qs.filter(cond)

    filters = []
    for fname, label in spec.filters:
        param = f"f_{fname}"
        selected = request.GET.get(param, "")
        mfield = spec.model._meta.get_field(fname)
        if mfield.is_relation:
            rel_qs = mfield.related_model.objects.all()
            from .access import CHOICE_SCOPE
            lookup = CHOICE_SCOPE.get(mfield.related_model.__name__)
            if lookup:
                rel_qs = scope_queryset(rel_qs, request.user, lookup)
            options = [(str(o.pk), str(o)) for o in rel_qs]
            if selected:
                qs = qs.filter(**{fname: selected})
        else:
            options = [(v, v) for v in spec.model.objects.exclude(**{f"{fname}__isnull": True})
                       .order_by(fname).values_list(fname, flat=True).distinct() if v]
            if selected:
                qs = qs.filter(**{fname: selected})
        filters.append({"param": param, "label": label, "options": options, "selected": selected})

    paginator = Paginator(qs, PAGE_SIZE)
    page = paginator.get_page(request.GET.get("page"))
    params = request.GET.copy()
    params.pop("page", None)

    return render(request, "crud/list.html", {
        "spec": spec, "page": page, "rows": build_rows(spec, page.object_list),
        "q": q, "filters": filters, "querystring": params.urlencode(), "total": paginator.count,
        "can_create": user_can(request.user, spec, "create"),
        "can_edit": user_can(request.user, spec, "edit") and bool(spec.fields),
        "can_delete": user_can(request.user, spec, "delete"),
        "add_url": reverse(spec.create_url) if spec.create_url else reverse("crud_create", args=[spec.key]),
        "has_form": bool(spec.fields) or bool(spec.create_url),
    })


# --- detail -----------------------------------------------------------------
@role_required("Admin", "Manager", "Cashier", "Attendant")
def crud_detail(request, key, pk):
    spec = get_spec(key)
    if get_role(request.user) not in spec.view_roles:
        return render(request, "403.html", status=403)
    obj = get_object_or_404(scoped(spec, request.user), pk=pk)

    fields = []
    for f in spec.model._meta.concrete_fields:
        if f.primary_key:
            continue
        value = getattr(obj, f"get_{f.name}_display")() if f.choices else getattr(obj, f.name)
        link = None
        if f.is_relation and value is not None and f.related_model in MODEL_KEYS:
            rk = MODEL_KEYS[f.related_model]
            if get_role(request.user) in REGISTRY[rk].view_roles:
                link = reverse("crud_detail", args=[rk, value.pk])
        kind = "text"
        if isinstance(f, dj_models.DecimalField):
            kind = "money" if any(w in f.name for w in ("amount", "price", "salary", "cost")) else "qty"
        elif isinstance(f, dj_models.DateTimeField):
            kind = "datetime"
        elif isinstance(f, dj_models.DateField):
            kind = "date"
        elif isinstance(f, dj_models.TimeField):
            kind = "time"
        fields.append({"label": f.verbose_name.title(), "value": value if kind != "text" else
                       (str(value) if value is not None else None), "kind": kind, "link": link})

    related = []
    for rel in spec.related:
        objs = rel.queryset(obj)
        related.append({"title": rel.title, "columns": rel.columns,
                        "rows": build_rows(spec, objs, rel.columns)})

    return render(request, "crud/detail.html", {
        "spec": spec, "obj": obj, "fields": fields, "related": related,
        "can_edit": user_can(request.user, spec, "edit") and bool(spec.fields),
        "can_delete": user_can(request.user, spec, "delete"),
    })


# --- create / edit ----------------------------------------------------------
def _form_view(request, key, pk=None):
    spec = get_spec(key)
    action = "edit" if pk else "create"
    if not spec.fields or not user_can(request.user, spec, action):
        return render(request, "403.html", status=403)
    instance = get_object_or_404(scoped(spec, request.user), pk=pk) if pk else None
    FormClass = make_form_class(spec)

    if request.method == "POST":
        form = FormClass(request.POST, instance=instance, user=request.user)
        if form.is_valid():
            obj = form.save()
            messages.success(request, f"{spec.title} “{obj}” saved successfully.")
            return redirect("crud_detail", key=spec.key, pk=obj.pk)
    else:
        form = FormClass(instance=instance, user=request.user)

    return render(request, "crud/form.html", {"spec": spec, "form": form, "obj": instance})


@role_required("Admin", "Manager", "Cashier", "Attendant")
def crud_create(request, key):
    return _form_view(request, key)


@role_required("Admin", "Manager", "Cashier", "Attendant")
def crud_edit(request, key, pk):
    return _form_view(request, key, pk)


# --- delete -----------------------------------------------------------------
@role_required("Admin", "Manager", "Cashier", "Attendant")
def crud_delete(request, key, pk):
    spec = get_spec(key)
    if not user_can(request.user, spec, "delete"):
        return render(request, "403.html", status=403)
    obj = get_object_or_404(scoped(spec, request.user), pk=pk)
    used_by = blockers(obj)

    if request.method == "POST":
        if used_by:
            messages.error(request, f"Cannot delete “{obj}” — it is used by {', '.join(used_by)}.")
            return redirect("crud_detail", key=spec.key, pk=obj.pk)
        name = str(obj)
        obj.delete()
        messages.success(request, f"{spec.title} “{name}” was deleted.")
        return redirect("crud_list", key=spec.key)

    return render(request, "crud/confirm_delete.html", {"spec": spec, "obj": obj, "used_by": used_by})
