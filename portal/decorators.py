from functools import wraps
from urllib.parse import urlencode

from django.contrib.auth import logout
from django.shortcuts import redirect, render
from django.urls import reverse

from .models import StaffProfile


def portal_login_required(view_function):
    @wraps(view_function)
    def wrapped_view(request, *args, **kwargs):
        if not request.user.is_authenticated:
            login_url = reverse("portal:login")
            query = urlencode({"next": request.get_full_path()})
            return redirect(f"{login_url}?{query}")

        profile, _ = StaffProfile.objects.get_or_create(
            user=request.user
        )

        if request.user.is_superuser:
            changed_fields = []

            if profile.role != StaffProfile.ROLE_SUPER_ADMIN:
                profile.role = StaffProfile.ROLE_SUPER_ADMIN
                changed_fields.append("role")

            if not profile.is_portal_active:
                profile.is_portal_active = True
                changed_fields.append("is_portal_active")

            if changed_fields:
                profile.save(update_fields=changed_fields)

        elif not profile.is_portal_active:
            logout(request)
            return redirect("portal:login")

        request.staff_profile = profile
        return view_function(request, *args, **kwargs)

    return wrapped_view


def roles_required(*allowed_roles):
    def decorator(view_function):
        @portal_login_required
        @wraps(view_function)
        def wrapped_view(request, *args, **kwargs):
            profile = request.staff_profile
            allowed = (
                request.user.is_superuser
                or profile.role in allowed_roles
            )

            if not allowed:
                return render(
                    request,
                    "portal/forbidden.html",
                    {"profile": profile},
                    status=403,
                )

            return view_function(request, *args, **kwargs)

        return wrapped_view

    return decorator
