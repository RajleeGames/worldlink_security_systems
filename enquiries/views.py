from django.contrib import messages
from django.db import transaction
from django.shortcuts import redirect, render

from pages.corporate_data import INDUSTRIES, PURPOSES
from .forms import InquiryForm
from .models import Inquiry, InquiryActivity
from .notifications import send_inquiry_notifications


def _get_client_ip(request):
    forwarded_for = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def _dispatch_notifications(inquiry_id):
    send_inquiry_notifications(inquiry_id)


def contact(request):
    if request.method == "POST":
        form = InquiryForm(request.POST)

        if form.is_valid():
            inquiry = form.save(commit=False)
            inquiry.client_ip = _get_client_ip(request)
            inquiry.user_agent = request.META.get(
                "HTTP_USER_AGENT",
                "",
            )[:300]
            inquiry.save()

            InquiryActivity.objects.create(
                inquiry=inquiry,
                activity_type="created",
                title="Enquiry submitted",
                detail="Submitted through the WorldLink public website.",
            )

            request.session["last_inquiry_id"] = inquiry.pk

            transaction.on_commit(
                lambda inquiry_id=inquiry.pk: _dispatch_notifications(
                    inquiry_id
                )
            )

            messages.success(
                request,
                (
                    "Your enquiry was received successfully. "
                    f"Reference: {inquiry.reference}"
                ),
            )
            return redirect("enquiries:success")
    else:
        initial = {}
        if request.GET.get("purpose") == "support":
            initial["message"] = "Technical support request\nEquipment or software:\nIssue:\nInstallation or enquiry reference (if available):\n"
        purpose = request.GET.get("purpose", "")
        if purpose in PURPOSES:
            initial["message"] = PURPOSES[purpose]
            if purpose == "corporate":
                industry = INDUSTRIES.get(request.GET.get("industry", ""))
                if industry:
                    initial["service"] = industry["service"]
                    initial["message"] = f'Industry: {industry["name"]}\n' + initial["message"]
        form = InquiryForm(initial=initial)

    return render(request, "enquiries/contact.html", {"form": form})


def contact_success(request):
    inquiry_id = request.session.get("last_inquiry_id")
    inquiry = None

    if inquiry_id:
        inquiry = Inquiry.objects.filter(pk=inquiry_id).first()

    return render(
        request,
        "enquiries/contact_success.html",
        {"inquiry": inquiry},
    )
