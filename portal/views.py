from urllib.parse import urlencode

from django.contrib import messages
from django.contrib.auth import login, logout
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_http_methods, require_POST

from enquiries.models import Inquiry, InquiryActivity
from enquiries.notifications import send_inquiry_notifications

from quotations.models import Quotation

from .decorators import portal_login_required
from .forms import InquiryNoteForm, InquiryUpdateForm, StaffLoginForm
from .models import StaffProfile


TERMINAL_STATUSES = {"rejected", "completed", "closed"}


def _safe_next_url(request):
    next_url = (
        request.POST.get("next")
        or request.GET.get("next")
        or ""
    )

    is_safe = (
        next_url
        and url_has_allowed_host_and_scheme(
            url=next_url,
            allowed_hosts={request.get_host()},
            require_https=request.is_secure(),
        )
    )

    if is_safe:
        return next_url

    return reverse("portal:dashboard")


def _portal_context(request, **extra):
    context = {
        "profile": request.staff_profile,
    }
    context.update(extra)
    return context


def _accessible_inquiries(request):
    profile = request.staff_profile

    queryset = Inquiry.objects.select_related(
        "assigned_to",
        "assigned_to__staff_profile",
    )

    if profile.can_view_all_enquiries:
        return queryset

    if profile.role == StaffProfile.ROLE_TECHNICIAN:
        return queryset.filter(assigned_to=request.user)

    return queryset.none()


def _record_activity(
    inquiry,
    actor,
    activity_type,
    title,
    detail="",
):
    return InquiryActivity.objects.create(
        inquiry=inquiry,
        actor=actor,
        activity_type=activity_type,
        title=title,
        detail=detail,
    )


@require_http_methods(["GET", "POST"])
def staff_login(request):
    if request.user.is_authenticated:
        return redirect("portal:dashboard")

    if request.method == "POST":
        form = StaffLoginForm(request=request, data=request.POST)

        if form.is_valid():
            user = form.get_user()
            login(request, user)

            if form.cleaned_data.get("remember_me"):
                request.session.set_expiry(60 * 60 * 24 * 14)
            else:
                request.session.set_expiry(0)

            profile, _ = StaffProfile.objects.get_or_create(user=user)
            profile.last_portal_login = timezone.now()
            profile.save(update_fields=["last_portal_login"])

            messages.success(
                request,
                f"Welcome back, {profile.display_name}.",
            )
            return redirect(_safe_next_url(request))
    else:
        form = StaffLoginForm(request=request)

    return render(
        request,
        "portal/login.html",
        {
            "form": form,
            "next": request.GET.get("next", ""),
        },
    )


@require_POST
@portal_login_required
def staff_logout(request):
    logout(request)
    messages.success(request, "You have signed out securely.")
    return redirect("portal:login")


@portal_login_required
def dashboard(request):
    profile = request.staff_profile
    today = timezone.localdate()
    now = timezone.now()

    inquiry_stats = {
        "new": 0,
        "open": 0,
        "today": 0,
        "overdue": 0,
        "assigned_to_me": 0,
        "notification_errors": 0,
    }
    recent_inquiries = []
    pipeline = []

    if profile.can_view_enquiries:
        inquiries = _accessible_inquiries(request)

        inquiry_stats = {
            "new": inquiries.filter(status="new").count(),
            "open": inquiries.exclude(
                status__in=TERMINAL_STATUSES
            ).count(),
            "today": inquiries.filter(created_at__date=today).count(),
            "overdue": inquiries.filter(
                follow_up_at__lt=now,
            ).exclude(status__in=TERMINAL_STATUSES).count(),
            "assigned_to_me": inquiries.filter(
                assigned_to=request.user
            ).count(),
            "notification_errors": inquiries.exclude(
                notification_error=""
            ).count(),
        }

        recent_inquiries = inquiries.order_by("-created_at")[:8]

        pipeline_statuses = [
            ("new", "New"),
            ("contacted", "Contacted"),
            ("site_assessment", "Site assessment"),
            ("quotation_preparation", "Preparing quote"),
            ("quoted", "Quotation sent"),
            ("in_progress", "In progress"),
            ("completed", "Completed"),
        ]
        pipeline = [
            {
                "key": key,
                "label": label,
                "count": inquiries.filter(status=key).count(),
            }
            for key, label in pipeline_statuses
        ]

    quotation_stats = {
        "draft": 0,
        "sent": 0,
        "accepted": 0,
        "value": 0,
    }
    recent_quotations = []

    if profile.can_view_quotations:
        quotations = Quotation.objects.select_related("inquiry")

        if not profile.can_manage_quotations:
            quotations = quotations.filter(
                inquiry__assigned_to=request.user,
                status__in=[
                    Quotation.STATUS_SENT,
                    Quotation.STATUS_ACCEPTED,
                ],
            )

        quotation_stats = {
            "draft": quotations.filter(status=Quotation.STATUS_DRAFT).count(),
            "sent": quotations.filter(status=Quotation.STATUS_SENT).count(),
            "accepted": quotations.filter(status=Quotation.STATUS_ACCEPTED).count(),
            "value": sum((quotation.total for quotation in quotations), 0),
        }
        recent_quotations = quotations.order_by("-issue_date", "-id")[:5]

    return render(
        request,
        "portal/dashboard.html",
        _portal_context(
            request,
            active_portal_section="dashboard",
            inquiry_stats=inquiry_stats,
            recent_inquiries=recent_inquiries,
            pipeline=pipeline,
            quotation_stats=quotation_stats,
            recent_quotations=recent_quotations,
            today=today,
        ),
    )


@portal_login_required
def inquiry_list(request):
    profile = request.staff_profile

    if not profile.can_view_enquiries:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    base_queryset = _accessible_inquiries(request)
    queryset = base_queryset

    filters = {
        "q": request.GET.get("q", "").strip(),
        "status": request.GET.get("status", "").strip(),
        "service": request.GET.get("service", "").strip(),
        "priority": request.GET.get("priority", "").strip(),
        "assigned": request.GET.get("assigned", "").strip(),
        "follow_up": request.GET.get("follow_up", "").strip(),
        "notifications": request.GET.get("notifications", "").strip(),
    }

    if filters["q"]:
        queryset = queryset.filter(
            Q(name__icontains=filters["q"])
            | Q(company__icontains=filters["q"])
            | Q(phone__icontains=filters["q"])
            | Q(email__icontains=filters["q"])
            | Q(location__icontains=filters["q"])
            | Q(message__icontains=filters["q"])
        )

    if filters["status"]:
        queryset = queryset.filter(status=filters["status"])

    if filters["service"]:
        queryset = queryset.filter(service=filters["service"])

    if filters["priority"]:
        queryset = queryset.filter(priority=filters["priority"])

    if filters["assigned"] == "unassigned":
        queryset = queryset.filter(assigned_to__isnull=True)
    elif filters["assigned"].isdigit():
        queryset = queryset.filter(assigned_to_id=filters["assigned"])

    now = timezone.now()
    today = timezone.localdate()

    if filters["follow_up"] == "overdue":
        queryset = queryset.filter(
            follow_up_at__lt=now
        ).exclude(status__in=TERMINAL_STATUSES)
    elif filters["follow_up"] == "today":
        queryset = queryset.filter(follow_up_at__date=today)
    elif filters["follow_up"] == "upcoming":
        queryset = queryset.filter(follow_up_at__gte=now)
    elif filters["follow_up"] == "none":
        queryset = queryset.filter(follow_up_at__isnull=True)

    if filters["notifications"] == "issues":
        queryset = queryset.exclude(notification_error="")
    elif filters["notifications"] == "pending":
        queryset = queryset.filter(
            Q(team_email_sent_at__isnull=True)
            | Q(sms_sent_at__isnull=True)
            | Q(customer_sms_sent_at__isnull=True)
            | (
                ~Q(email="")
                & Q(customer_email_sent_at__isnull=True)
            )
        )

    queryset = queryset.order_by("-created_at")

    paginator = Paginator(queryset, 20)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    staff_members = (
        StaffProfile.objects.filter(
            is_portal_active=True,
            role__in=[
                StaffProfile.ROLE_SUPER_ADMIN,
                StaffProfile.ROLE_SALES_SUPPORT,
                StaffProfile.ROLE_TECHNICIAN,
            ],
        )
        .select_related("user")
        .order_by("user__first_name", "user__username")
    )

    stats = {
        "all": base_queryset.count(),
        "new": base_queryset.filter(status="new").count(),
        "open": base_queryset.exclude(
            status__in=TERMINAL_STATUSES
        ).count(),
        "overdue": base_queryset.filter(
            follow_up_at__lt=now
        ).exclude(status__in=TERMINAL_STATUSES).count(),
    }

    return render(
        request,
        "portal/inquiry_list.html",
        _portal_context(
            request,
            active_portal_section="enquiries",
            page_obj=page_obj,
            filters=filters,
            query_string=query_params.urlencode(),
            stats=stats,
            staff_members=staff_members,
            status_choices=Inquiry.STATUS_CHOICES,
            service_choices=Inquiry.SERVICE_CHOICES,
            priority_choices=Inquiry.PRIORITY_CHOICES,
        ),
    )


@portal_login_required
def inquiry_detail(request, pk):
    profile = request.staff_profile

    if not profile.can_view_enquiries:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    inquiry = get_object_or_404(_accessible_inquiries(request), pk=pk)
    activities = inquiry.activities.select_related("actor").all()

    update_form = None
    if profile.can_manage_enquiries:
        update_form = InquiryUpdateForm(instance=inquiry)

    return render(
        request,
        "portal/inquiry_detail.html",
        _portal_context(
            request,
            active_portal_section="enquiries",
            inquiry=inquiry,
            activities=activities,
            update_form=update_form,
            note_form=InquiryNoteForm(),
        ),
    )


@require_POST
@portal_login_required
def inquiry_update(request, pk):
    profile = request.staff_profile

    if not profile.can_manage_enquiries:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    inquiry = get_object_or_404(_accessible_inquiries(request), pk=pk)
    original = {
        "status": inquiry.status,
        "priority": inquiry.priority,
        "assigned_to_id": inquiry.assigned_to_id,
        "follow_up_at": inquiry.follow_up_at,
    }

    form = InquiryUpdateForm(request.POST, instance=inquiry)

    if not form.is_valid():
        messages.error(request, "Review the workflow fields and try again.")
        return redirect("portal:inquiry_detail", pk=inquiry.pk)

    with transaction.atomic():
        inquiry = form.save(commit=False)

        if inquiry.status != "new" and not inquiry.last_contacted_at:
            inquiry.last_contacted_at = timezone.now()

        inquiry.save()

        changes = []

        if original["status"] != inquiry.status:
            changes.append(
                "Status changed from "
                f"{dict(Inquiry.STATUS_CHOICES).get(original['status'])} "
                f"to {inquiry.get_status_display()}."
            )

        if original["priority"] != inquiry.priority:
            changes.append(
                "Priority changed from "
                f"{dict(Inquiry.PRIORITY_CHOICES).get(original['priority'])} "
                f"to {inquiry.get_priority_display()}."
            )

        if original["assigned_to_id"] != inquiry.assigned_to_id:
            if inquiry.assigned_to:
                assignee = (
                    inquiry.assigned_to.get_full_name().strip()
                    or inquiry.assigned_to.email
                    or inquiry.assigned_to.username
                )
            else:
                assignee = "Unassigned"
            changes.append(f"Assigned staff changed to {assignee}.")

        if original["follow_up_at"] != inquiry.follow_up_at:
            follow_up = (
                timezone.localtime(inquiry.follow_up_at).strftime(
                    "%d %b %Y, %H:%M"
                )
                if inquiry.follow_up_at
                else "Not scheduled"
            )
            changes.append(f"Next follow-up changed to {follow_up}.")

        _record_activity(
            inquiry=inquiry,
            actor=request.user,
            activity_type="workflow",
            title="Workflow updated",
            detail="\n".join(changes) or "Workflow details saved.",
        )

    messages.success(request, "Enquiry workflow updated.")
    return redirect("portal:inquiry_detail", pk=inquiry.pk)


@require_POST
@portal_login_required
def inquiry_add_note(request, pk):
    profile = request.staff_profile

    if not profile.can_add_enquiry_notes:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    inquiry = get_object_or_404(_accessible_inquiries(request), pk=pk)
    form = InquiryNoteForm(request.POST)

    if form.is_valid():
        _record_activity(
            inquiry=inquiry,
            actor=request.user,
            activity_type="note",
            title="Internal note added",
            detail=form.cleaned_data["note"],
        )
        messages.success(request, "Internal note added.")
    else:
        messages.error(request, "Write a valid internal note.")

    return redirect("portal:inquiry_detail", pk=inquiry.pk)


@require_POST
@portal_login_required
def inquiry_mark_contacted(request, pk):
    profile = request.staff_profile

    if not profile.can_manage_enquiries:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    inquiry = get_object_or_404(_accessible_inquiries(request), pk=pk)
    previous_status = inquiry.status
    inquiry.status = "contacted"
    inquiry.last_contacted_at = timezone.now()
    inquiry.save(update_fields=[
        "status",
        "is_contacted",
        "last_contacted_at",
        "updated_at",
    ])

    _record_activity(
        inquiry=inquiry,
        actor=request.user,
        activity_type="contact",
        title="Customer marked as contacted",
        detail=(
            "Previous status: "
            f"{dict(Inquiry.STATUS_CHOICES).get(previous_status, previous_status)}."
        ),
    )

    messages.success(request, "Customer marked as contacted.")
    return redirect("portal:inquiry_detail", pk=inquiry.pk)


@require_POST
@portal_login_required
def inquiry_retry_notifications(request, pk):
    profile = request.staff_profile

    if not profile.can_manage_enquiries:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    inquiry = get_object_or_404(_accessible_inquiries(request), pk=pk)
    result = send_inquiry_notifications(inquiry.pk, force=False)

    if result["successful"]:
        messages.success(request, "Missing notifications were completed.")
    else:
        messages.warning(
            request,
            "Some notifications still failed. Review the communication panel.",
        )

    return redirect("portal:inquiry_detail", pk=inquiry.pk)
