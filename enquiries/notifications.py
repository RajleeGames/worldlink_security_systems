import logging
from textwrap import shorten

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.urls import NoReverseMatch, reverse
from django.utils import timezone

from .beem import send_sms, send_sms_batch
from .models import Inquiry, InquiryActivity


logger = logging.getLogger(__name__)


class NotificationConfigurationError(RuntimeError):
    pass


def _absolute_review_url(inquiry):
    base_url = str(
        getattr(settings, "SITE_BASE_URL", "") or ""
    ).rstrip("/")

    try:
        review_path = reverse(
            "portal:inquiry_detail",
            args=[inquiry.pk],
        )
    except NoReverseMatch:
        review_path = reverse(
            "admin:enquiries_inquiry_change",
            args=[inquiry.pk],
        )

    if not base_url:
        return review_path

    return f"{base_url}{review_path}"


def _team_email_recipients():
    recipients = getattr(settings, "WORLDLINK_INQUIRY_EMAILS", [])
    return [
        str(email).strip()
        for email in recipients
        if str(email).strip()
    ]


def _team_sms_recipients():
    recipients = getattr(settings, "WORLDLINK_ALERT_PHONES", [])
    return [
        str(phone).strip()
        for phone in recipients
        if str(phone).strip()
    ]


def _send_team_email(inquiry):
    recipients = _team_email_recipients()

    if not recipients:
        raise NotificationConfigurationError(
            "WORLDLINK_INQUIRY_EMAILS is empty."
        )

    review_url = _absolute_review_url(inquiry)
    context = {
        "inquiry": inquiry,
        "admin_url": review_url,
        "site_name": "WorldLink Security Systems",
    }
    subject = (
        f"New website enquiry {inquiry.reference}: "
        f"{inquiry.get_service_display()}"
    )
    text_content = "\n".join(
        [
            "New WorldLink website enquiry",
            "",
            f"Reference: {inquiry.reference}",
            f"Name: {inquiry.name}",
            f"Company: {inquiry.company or 'Not provided'}",
            f"Phone: {inquiry.phone}",
            f"Email: {inquiry.email or 'Not provided'}",
            f"Service: {inquiry.get_service_display()}",
            f"Location: {inquiry.location or 'Not provided'}",
            "",
            "Customer message:",
            inquiry.message,
            "",
            f"Review enquiry: {review_url}",
        ]
    )
    html_content = render_to_string(
        "emails/inquiry_team.html",
        context,
    )
    reply_to = [inquiry.email] if inquiry.email else []

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=recipients,
        reply_to=reply_to,
    )
    email.attach_alternative(html_content, "text/html")

    sent_count = email.send(fail_silently=False)
    if sent_count != 1:
        raise RuntimeError(
            "The WorldLink notification email was not accepted."
        )


def _send_customer_email(inquiry):
    if not inquiry.email:
        return False

    context = {
        "inquiry": inquiry,
        "site_name": "WorldLink Security Systems",
        "contact_email": getattr(
            settings,
            "WORLDLINK_PUBLIC_EMAIL",
            settings.EMAIL_HOST_USER,
        ),
    }
    subject = f"We received your WorldLink enquiry ({inquiry.reference})"
    text_content = "\n".join(
        [
            f"Hello {inquiry.name},",
            "",
            "Thank you for contacting WorldLink Security Systems.",
            "",
            f"Reference: {inquiry.reference}",
            f"Service: {inquiry.get_service_display()}",
            f"Location: {inquiry.location or 'Not provided'}",
            "",
            (
                "Our technical team will review your request and contact "
                "you using the details you provided."
            ),
            "",
            "WorldLink Security Systems",
            "Linking security to every corner.",
        ]
    )
    html_content = render_to_string(
        "emails/inquiry_customer.html",
        context,
    )

    email = EmailMultiAlternatives(
        subject=subject,
        body=text_content,
        from_email=settings.DEFAULT_FROM_EMAIL,
        to=[inquiry.email],
    )
    email.attach_alternative(html_content, "text/html")

    sent_count = email.send(fail_silently=False)
    if sent_count != 1:
        raise RuntimeError(
            "The customer confirmation email was not accepted."
        )

    return True


def _send_team_sms(inquiry):
    recipients = _team_sms_recipients()
    if not recipients:
        return False

    message_preview = shorten(
        " ".join(inquiry.message.split()),
        width=75,
        placeholder="...",
    )
    sms_message = (
        f"New website enquiry {inquiry.reference}. "
        f"{inquiry.name}, {inquiry.phone}. "
        f"{inquiry.get_service_display()}. "
        f"Location: {inquiry.location or 'Not provided'}. "
        f"{message_preview}"
    )

    send_sms_batch(recipients=recipients, message=sms_message)
    return True


def _send_customer_sms(inquiry):
    enabled = getattr(settings, "WORLDLINK_SEND_CUSTOMER_SMS", True)
    if not enabled:
        return False

    first_name = inquiry.name.split()[0] if inquiry.name.split() else inquiry.name
    sms_message = (
        f"Hello {first_name}, thank you for contacting WorldLink Security "
        f"Systems. Your {inquiry.get_service_display()} enquiry was "
        f"received. Ref: {inquiry.reference}. Our team will contact you soon."
    )

    send_sms(phone=inquiry.phone, message=sms_message)
    return True


def send_inquiry_notifications(inquiry_id, force=False):
    inquiry = Inquiry.objects.get(pk=inquiry_id)
    errors = []
    completed = []
    updates = {"last_notification_attempt_at": timezone.now()}

    if force or not inquiry.team_email_sent_at:
        try:
            _send_team_email(inquiry)
            updates["team_email_sent_at"] = timezone.now()
            completed.append("WorldLink email")
        except Exception as exc:
            logger.exception(
                "Failed to send WorldLink email for enquiry %s",
                inquiry.pk,
            )
            errors.append(f"Team email: {exc}")

    if inquiry.email and (
        force or not inquiry.customer_email_sent_at
    ):
        try:
            if _send_customer_email(inquiry):
                updates["customer_email_sent_at"] = timezone.now()
                completed.append("customer email")
        except Exception as exc:
            logger.exception(
                "Failed to send customer email for enquiry %s",
                inquiry.pk,
            )
            errors.append(f"Customer email: {exc}")

    if force or not inquiry.sms_sent_at:
        try:
            if _send_team_sms(inquiry):
                updates["sms_sent_at"] = timezone.now()
                completed.append("WorldLink SMS")
        except Exception as exc:
            logger.exception(
                "Failed to send WorldLink SMS for enquiry %s",
                inquiry.pk,
            )
            errors.append(f"Team SMS: {exc}")

    if force or not inquiry.customer_sms_sent_at:
        try:
            if _send_customer_sms(inquiry):
                updates["customer_sms_sent_at"] = timezone.now()
                completed.append("customer SMS")
        except Exception as exc:
            logger.exception(
                "Failed to send customer SMS for enquiry %s",
                inquiry.pk,
            )
            errors.append(f"Customer SMS: {exc}")

    updates["notification_error"] = "\n".join(errors)
    Inquiry.objects.filter(pk=inquiry.pk).update(**updates)

    if completed or errors:
        InquiryActivity.objects.create(
            inquiry=inquiry,
            activity_type="notification",
            title=(
                "Notifications completed"
                if not errors
                else "Notification attempt completed with issues"
            ),
            detail="\n".join(
                [
                    f"Completed: {', '.join(completed) or 'None'}.",
                    f"Errors: {'; '.join(errors) or 'None'}.",
                ]
            ),
        )

    return {
        "inquiry_id": inquiry.pk,
        "reference": inquiry.reference,
        "errors": errors,
        "successful": not errors,
    }
