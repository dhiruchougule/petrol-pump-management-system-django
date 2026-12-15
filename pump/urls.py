from django.urls import path

from . import crud_views, dashboard, reports, transactions

urlpatterns = [
    path("", dashboard.dashboard, name="dashboard"),
    # transactional screens (must come before the generic <key> routes)
    path("sales/new/", transactions.sale_create, name="sale_create"),
    path("purchases/new/", transactions.purchase_create, name="purchase_create"),
    # reports
    path("reports/", reports.reports_index, name="reports_index"),
    path("reports/<slug:name>/", reports.report_view, name="report_view"),
    # generic CRUD for every registered module
    path("<slug:key>/", crud_views.crud_list, name="crud_list"),
    path("<slug:key>/add/", crud_views.crud_create, name="crud_create"),
    path("<slug:key>/<int:pk>/", crud_views.crud_detail, name="crud_detail"),
    path("<slug:key>/<int:pk>/edit/", crud_views.crud_edit, name="crud_edit"),
    path("<slug:key>/<int:pk>/delete/", crud_views.crud_delete, name="crud_delete"),
]
