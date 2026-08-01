from urllib.parse import urlencode

from django.contrib import messages
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_GET, require_http_methods, require_POST

from enquiries.models import Inquiry, InquiryActivity
from portal.decorators import portal_login_required
from portal.models import StaffProfile

from .forms import (
    QuotationForm,
    QuotationItemFormSet,
    QuotationNoteForm,
    QuotationSettingsForm,
)
from .models import (
    Quotation,
    QuotationActivity,
    QuotationItem,
    QuotationSettings,
)
from .services.pdf import build_quotation_pdf


TERMINAL_QUOTATION_STATUSES = {
    Quotation.STATUS_ACCEPTED,
    Quotation.STATUS_REJECTED,
    Quotation.STATUS_CANCELLED,
}


def _portal_context(request, **extra):
    context = {
        "profile": request.staff_profile,
        "active_portal_section": "quotations",
    }
    context.update(extra)
    return context


def _can_view_quotations(profile):
    return profile.can_view_quotations


def _can_manage_quotations(profile):
    return profile.can_manage_quotations


def _accessible_quotations(request):
    profile = request.staff_profile
    queryset = Quotation.objects.select_related(
        "inquiry",
        "created_by",
        "updated_by",
    ).prefetch_related("items")

    if profile.can_manage_quotations:
        return queryset

    if profile.role == StaffProfile.ROLE_TECHNICIAN:
        return queryset.filter(
            inquiry__assigned_to=request.user,
            status__in=[
                Quotation.STATUS_SENT,
                Quotation.STATUS_ACCEPTED,
            ],
        )

    return queryset.none()


def _quotation_or_403(request, pk, manage=False):
    profile = request.staff_profile

    if manage and not _can_manage_quotations(profile):
        return None

    if not manage and not _can_view_quotations(profile):
        return None

    return get_object_or_404(_accessible_quotations(request), pk=pk)


def _save_item_formset(formset):
    formset.save()
    position = 1

    for item_form in formset.forms:
        if not item_form.cleaned_data or item_form.cleaned_data.get("DELETE"):
            continue

        instance = item_form.instance
        if not instance.pk:
            continue

        if instance.position != position:
            instance.position = position
            instance.save(update_fields=["position"])

        position += 1


def _record_activity(
    quotation,
    actor,
    activity_type,
    title,
    detail="",
):
    return QuotationActivity.objects.create(
        quotation=quotation,
        actor=actor,
        activity_type=activity_type,
        title=title,
        detail=detail,
    )


def _update_inquiry_from_quotation(quotation):
    inquiry = quotation.inquiry
    if not inquiry:
        return

    old_status = inquiry.status

    if quotation.status == Quotation.STATUS_DRAFT:
        inquiry.status = "quotation_preparation"
    elif quotation.status == Quotation.STATUS_SENT:
        inquiry.status = "quoted"
    elif quotation.status == Quotation.STATUS_ACCEPTED:
        inquiry.status = "accepted"
    elif quotation.status == Quotation.STATUS_REJECTED:
        inquiry.status = "rejected"

    if inquiry.status != old_status:
        inquiry.save(update_fields=["status", "is_contacted", "updated_at"])
        InquiryActivity.objects.create(
            inquiry=inquiry,
            actor=quotation.updated_by or quotation.created_by,
            activity_type="workflow",
            title=f"Enquiry moved to {inquiry.get_status_display()}",
            detail=f"Updated automatically from quotation {quotation.number}.",
        )


@portal_login_required
@require_GET
def quotation_list(request):
    profile = request.staff_profile

    if not _can_view_quotations(profile):
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    base_queryset = _accessible_quotations(request)
    queryset = base_queryset

    filters = {
        "q": request.GET.get("q", "").strip(),
        "status": request.GET.get("status", "").strip(),
        "document_type": request.GET.get("document_type", "").strip(),
        "layout_type": request.GET.get("layout_type", "").strip(),
    }

    if filters["q"]:
        queryset = queryset.filter(
            Q(number__icontains=filters["q"])
            | Q(customer_name__icontains=filters["q"])
            | Q(customer_company__icontains=filters["q"])
            | Q(customer_phone__icontains=filters["q"])
            | Q(customer_email__icontains=filters["q"])
            | Q(project_title__icontains=filters["q"])
        )

    if filters["status"]:
        if filters["status"] == Quotation.STATUS_EXPIRED:
            queryset = queryset.filter(
                valid_until__lt=timezone.localdate(),
                status__in=[Quotation.STATUS_DRAFT, Quotation.STATUS_SENT],
            )
        else:
            queryset = queryset.filter(status=filters["status"])

    if filters["document_type"]:
        queryset = queryset.filter(document_type=filters["document_type"])

    if filters["layout_type"]:
        queryset = queryset.filter(layout_type=filters["layout_type"])

    paginator = Paginator(queryset.order_by("-issue_date", "-id"), 15)
    page_obj = paginator.get_page(request.GET.get("page"))

    query_params = request.GET.copy()
    query_params.pop("page", None)

    today = timezone.localdate()
    stats = {
        "all": base_queryset.count(),
        "draft": base_queryset.filter(status=Quotation.STATUS_DRAFT).count(),
        "sent": base_queryset.filter(status=Quotation.STATUS_SENT).count(),
        "accepted": base_queryset.filter(status=Quotation.STATUS_ACCEPTED).count(),
        "expired": base_queryset.filter(
            valid_until__lt=today,
            status__in=[Quotation.STATUS_DRAFT, Quotation.STATUS_SENT],
        ).count(),
    }

    return render(
        request,
        "quotations/list.html",
        _portal_context(
            request,
            page_obj=page_obj,
            filters=filters,
            stats=stats,
            status_choices=Quotation.STATUS_CHOICES,
            document_type_choices=Quotation.DOCUMENT_TYPE_CHOICES,
            layout_type_choices=Quotation.LAYOUT_TYPE_CHOICES,
            query_string=query_params.urlencode(),
        ),
    )


@portal_login_required
@require_http_methods(["GET", "POST"])
def quotation_create(request):
    profile = request.staff_profile

    if not _can_manage_quotations(profile):
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    inquiry = None
    inquiry_id = request.GET.get("inquiry") or request.POST.get("inquiry_id")
    if inquiry_id:
        inquiry = get_object_or_404(Inquiry, pk=inquiry_id)

    quotation = Quotation(inquiry=inquiry)

    if request.method == "POST":
        form = QuotationForm(
            request.POST,
            request.FILES,
            instance=quotation,
            inquiry=inquiry,
        )
        layout_type = request.POST.get(
            "layout_type",
            Quotation.LAYOUT_EQUIPMENT,
        )
        formset = QuotationItemFormSet(
            request.POST,
            request.FILES,
            instance=quotation,
            prefix="items",
            form_kwargs={"layout_type": layout_type},
        )

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                quotation = form.save(commit=False)
                quotation.inquiry = inquiry
                quotation.created_by = request.user
                quotation.updated_by = request.user
                quotation.save()

                formset.instance = quotation
                _save_item_formset(formset)

                _record_activity(
                    quotation,
                    request.user,
                    QuotationActivity.TYPE_CREATED,
                    "Quotation created",
                    f"Created as {quotation.get_document_type_display()}.",
                )
                _update_inquiry_from_quotation(quotation)

            messages.success(
                request,
                f"Quotation {quotation.number} was created successfully.",
            )
            return redirect("quotations:detail", pk=quotation.pk)
    else:
        form = QuotationForm(instance=quotation, inquiry=inquiry)
        initial_layout = form.initial.get(
            "layout_type",
            Quotation.LAYOUT_EQUIPMENT,
        )
        line_type = (
            QuotationItem.LINE_SERVICE
            if initial_layout == Quotation.LAYOUT_SERVICE
            else QuotationItem.LINE_ITEM
        )
        item_initial = []
        if inquiry:
            item_initial.append(
                {
                    "position": 1,
                    "line_type": line_type,
                    "title": inquiry.get_service_display(),
                    "description": inquiry.message,
                    "quantity": 1,
                    "unit_price": 0,
                    "amount": 0,
                }
            )

        formset = QuotationItemFormSet(
            instance=quotation,
            prefix="items",
            form_kwargs={"layout_type": initial_layout},
            initial=item_initial,
        )

    return render(
        request,
        "quotations/form.html",
        _portal_context(
            request,
            form=form,
            formset=formset,
            inquiry=inquiry,
            quotation=None,
            form_title="Create quotation",
            form_subtitle=(
                f"Prepared from enquiry {inquiry.reference}."
                if inquiry
                else "Create an A4 quotation, proforma invoice or invoice."
            ),
        ),
    )


@portal_login_required
@require_http_methods(["GET", "POST"])
def quotation_update(request, pk):
    quotation = _quotation_or_403(request, pk, manage=True)
    if quotation is None:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    if request.method == "POST":
        form = QuotationForm(
            request.POST,
            request.FILES,
            instance=quotation,
        )
        layout_type = request.POST.get("layout_type", quotation.layout_type)
        formset = QuotationItemFormSet(
            request.POST,
            request.FILES,
            instance=quotation,
            prefix="items",
            form_kwargs={"layout_type": layout_type},
        )

        if form.is_valid() and formset.is_valid():
            with transaction.atomic():
                quotation = form.save(commit=False)
                quotation.updated_by = request.user
                quotation.save()
                _save_item_formset(formset)

                _record_activity(
                    quotation,
                    request.user,
                    QuotationActivity.TYPE_UPDATED,
                    "Quotation updated",
                    "Customer, project, line items or document details were updated.",
                )
                _update_inquiry_from_quotation(quotation)

            messages.success(
                request,
                f"Quotation {quotation.number} was updated.",
            )
            return redirect("quotations:detail", pk=quotation.pk)
    else:
        form = QuotationForm(instance=quotation)
        formset = QuotationItemFormSet(
            instance=quotation,
            prefix="items",
            form_kwargs={"layout_type": quotation.layout_type},
        )

    return render(
        request,
        "quotations/form.html",
        _portal_context(
            request,
            form=form,
            formset=formset,
            inquiry=quotation.inquiry,
            quotation=quotation,
            form_title=f"Edit {quotation.number}",
            form_subtitle="Update the document and regenerate its A4 PDF.",
        ),
    )


@portal_login_required
@require_GET
def quotation_detail(request, pk):
    quotation = _quotation_or_403(request, pk)
    if quotation is None:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    return render(
        request,
        "quotations/detail.html",
        _portal_context(
            request,
            quotation=quotation,
            items=quotation.items.all(),
            activities=quotation.activities.select_related("actor"),
            note_form=QuotationNoteForm(),
        ),
    )


@portal_login_required
@require_GET
def quotation_print(request, pk):
    quotation = _quotation_or_403(request, pk)
    if quotation is None:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    return render(
        request,
        "quotations/print.html",
        {
            "quotation": quotation,
            "items": quotation.items.all(),
            "defaults": QuotationSettings.load(),
        },
    )


@portal_login_required
@require_GET
def quotation_pdf(request, pk):
    quotation = _quotation_or_403(request, pk)
    if quotation is None:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    pdf_bytes = build_quotation_pdf(quotation, actor=request.user)
    response = HttpResponse(pdf_bytes, content_type="application/pdf")
    response["Content-Disposition"] = (
        f'attachment; filename="{quotation.number}.pdf"'
    )
    return response


@portal_login_required
@require_POST
def quotation_set_status(request, pk, status):
    quotation = _quotation_or_403(request, pk, manage=True)
    if quotation is None:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    allowed_statuses = dict(Quotation.STATUS_CHOICES)
    if status not in allowed_statuses:
        messages.error(request, "That quotation status is not valid.")
        return redirect("quotations:detail", pk=quotation.pk)

    old_status = quotation.status
    quotation.status = status
    quotation.updated_by = request.user
    quotation.save(update_fields=[
        "status",
        "updated_by",
        "sent_at",
        "accepted_at",
        "updated_at",
    ])

    _record_activity(
        quotation,
        request.user,
        QuotationActivity.TYPE_STATUS,
        f"Status changed to {quotation.get_status_display()}",
        f"Previous status: {dict(Quotation.STATUS_CHOICES).get(old_status, old_status)}.",
    )
    _update_inquiry_from_quotation(quotation)

    messages.success(
        request,
        f"{quotation.number} is now {quotation.get_status_display().lower()}.",
    )
    return redirect("quotations:detail", pk=quotation.pk)


@portal_login_required
@require_POST
def quotation_add_note(request, pk):
    quotation = _quotation_or_403(request, pk)
    if quotation is None:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    form = QuotationNoteForm(request.POST)
    if form.is_valid():
        _record_activity(
            quotation,
            request.user,
            QuotationActivity.TYPE_NOTE,
            "Internal note added",
            form.cleaned_data["note"],
        )
        messages.success(request, "Internal quotation note added.")
    else:
        messages.error(request, "The note could not be saved.")

    return redirect("quotations:detail", pk=quotation.pk)


@portal_login_required
@require_http_methods(["GET", "POST"])
def quotation_defaults(request):
    profile = request.staff_profile
    if not profile.can_manage_quotation_defaults:
        return render(
            request,
            "portal/forbidden.html",
            _portal_context(request),
            status=403,
        )

    defaults = QuotationSettings.load()

    if request.method == "POST":
        form = QuotationSettingsForm(
            request.POST,
            request.FILES,
            instance=defaults,
        )
        if form.is_valid():
            form.save()
            messages.success(
                request,
                "Quotation defaults were updated successfully.",
            )
            return redirect("quotations:defaults")
    else:
        form = QuotationSettingsForm(instance=defaults)

    return render(
        request,
        "quotations/defaults.html",
        _portal_context(
            request,
            form=form,
            defaults=defaults,
        ),
    )
