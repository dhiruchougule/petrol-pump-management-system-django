from django.contrib import messages
from django.contrib.auth import get_user_model
from django.shortcuts import get_object_or_404, redirect, render

from pump.access import role_required

from .forms import UserForm
from .roles import get_employee, get_role

User = get_user_model()


@role_required("Admin")
def user_list(request):
    users = User.objects.select_related("profile__employee__branch").prefetch_related("groups").order_by("username")
    rows = [{"user": u, "role": get_role(u), "employee": get_employee(u)} for u in users]
    return render(request, "accounts/user_list.html", {"rows": rows})


@role_required("Admin")
def user_create(request):
    form = UserForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        u = form.save()
        messages.success(request, f"User “{u.username}” created.")
        return redirect("user_list")
    return render(request, "accounts/user_form.html", {"form": form, "obj": None})


@role_required("Admin")
def user_edit(request, pk):
    obj = get_object_or_404(User, pk=pk)
    form = UserForm(request.POST or None, user_obj=obj)
    if request.method == "POST" and form.is_valid():
        if obj == request.user and not form.cleaned_data["is_active"]:
            messages.error(request, "You cannot deactivate your own account.")
        else:
            form.save()
            messages.success(request, f"User “{obj.username}” updated.")
            return redirect("user_list")
    return render(request, "accounts/user_form.html", {"form": form, "obj": obj})
