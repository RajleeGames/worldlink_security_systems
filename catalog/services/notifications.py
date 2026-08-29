import base64
import json
import logging
import re
from dataclasses import dataclass, field
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from django.conf import settings
from django.core.mail import EmailMultiAlternatives
from django.template.loader import render_to_string
from django.utils.html import strip_tags

from catalog.models import CatalogEnquiry

logger = logging.getLogger(__name__)


@dataclass
class NotificationResult:
    owner_email_sent: bool = False
    customer_email_sent: bool = False
    owner_sms_sent: bool = False
    customer_sms_sent: bool = False
    errors: list[str] = field(default_factory=list)

    @property
    def any_sent(self):
        return any(
            (
                self.owner_email_sent,
                self.customer_email_sent,
                self.owner_sms_sent,
                self.customer_sms_sent,
            )
        )


def normalize_phone_for_beem(raw_phone):
    """
    Normalize common Tanzania phone formats for Beem.

    Examples:
    +255 780 850 748 -> 255780850748
    0780850748       -> 255780850748
    780850748        -> 255780850748

    International numbers that are already supplied with a country code are
    preserved as digits only when they have a reasonable E.164 length.
    """
    if not raw_phone:
        return None

    value = str(raw_phone).strip()
    value = re.sub(r"[^0-9+]", "", value)

    if value.startswith("+"):
        value = value[1:]

    value = re.sub(r"\D", "", value)
    if not value:
        return None

    if value.startswith("00"):
        value = value[2:]

    if value.startswith("0") and len(value) >= 9:
        value = "255" + value[1:]
    elif len(value) == 9 and value[0] in {"6", "7"}:
        value = "255" + value

    if 9 <= len(value) <= 15:
        return value

    return None


def _site_base_url():
    return str(
        getattr(settings, "SITE_BASE_URL", "https://worldlinksecurity.co.tz")
        or "https://worldlinksecurity.co.tz"
    ).rstrip("/")


def _owner_emails():
    configured = getattr(settings, "WORLDLINK_INQUIRY_EMAILS", None) or []

    if isinstance(configured, str):
        configured = [x.strip() for x in configured.split(",") if x.strip()]

    emails = [str(x).strip() for x in configured if str(x).strip()]

    if not emails:
        fallback = (
            getattr(settings, "WORLDLINK_PUBLIC_EMAIL", "")
            or getattr(settings, "EMAIL_HOST_USER", "")
        )
        if fallback:
            emails = [str(fallback).strip()]

    # Keep order while removing duplicates.
    return list(dict.fromkeys(emails))


def _owner_phones():
    configured = getattr(settings, "WORLDLINK_ALERT_PHONES", None) or []

    if isinstance(configured, str):
        configured = [x.strip() for x in configured.split(",") if x.strip()]

    normalized = []
    for phone in configured:
        clean = normalize_phone_for_beem(phone)
        if clean:
            normalized.append(clean)

    return list(dict.fromkeys(normalized))


def _enquiry_reference(enquiry):
    return f"WL-SHOP-{enquiry.pk:06d}"


def _item_name(enquiry):
    if enquiry.hardware_product_id and enquiry.hardware_product:
        return enquiry.hardware_product.name
    if enquiry.software_product_id and enquiry.software_product:
        return enquiry.software_product.name
    return "WorldLink shop enquiry"


def _item_url(enquiry):
    base = _site_base_url()

    if enquiry.hardware_product_id and enquiry.hardware_product:
        return f"{base}{enquiry.hardware_product.get_absolute_url()}"

    if enquiry.software_product_id and enquiry.software_product:
        try:
            return f"{base}{enquiry.software_product.get_absolute_url()}"
        except Exception:
            return f"{base}/shop/"

    return f"{base}/shop/"


def _admin_url(enquiry):
    return f"{_site_base_url()}/admin/catalog/catalogenquiry/{enquiry.pk}/change/"


def _price_label(enquiry):
    product = enquiry.hardware_product
    if not product:
        return "Quotation required"

    if product.price_mode == product.PriceMode.CONTACT or product.price is None:
        return "Contact for price"

    amount = f"TZS {product.price:,.0f}"
    if product.price_mode == product.PriceMode.FROM:
        return f"From {amount}"
    return amount


def _mail_context(enquiry):
    return {
        "enquiry": enquiry,
        "reference": _enquiry_reference(enquiry),
        "item_name": _item_name(enquiry),
        "item_url": _item_url(enquiry),
        "admin_url": _admin_url(enquiry),
        "price_label": _price_label(enquiry),
        "public_email": getattr(
            settings,
            "WORLDLINK_PUBLIC_EMAIL",
            getattr(settings, "EMAIL_HOST_USER", "info@worldlinksecurity.co.tz"),
        ),
    }


def _send_owner_email(enquiry):
    recipients = _owner_emails()
    if not recipients:
        logger.warning(
            "Catalog enquiry %s: no WORLDLINK_INQUIRY_EMAILS configured.",
            enquiry.pk,
        )
        return False

    context = _mail_context(enquiry)
    subject = (
        f"New shop enquiry {context['reference']} — "
        f"{context['item_name']}"
    )
    html = render_to_string("catalog/emails/enquiry_owner.html", context)
    text = strip_tags(html)

    from_email = (
        getattr(settings, "DEFAULT_FROM_EMAIL", "")
        or getattr(settings, "EMAIL_HOST_USER", "")
    )

    reply_to = [enquiry.email] if enquiry.email else None

    message = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=from_email,
        to=recipients,
        reply_to=reply_to,
    )
    message.attach_alternative(html, "text/html")
    message.send(fail_silently=False)
    return True


def _send_customer_email(enquiry):
    if not enquiry.email:
        return False

    context = _mail_context(enquiry)
    subject = f"WorldLink received your enquiry — {context['reference']}"
    html = render_to_string("catalog/emails/enquiry_customer.html", context)
    text = strip_tags(html)

    from_email = (
        getattr(settings, "DEFAULT_FROM_EMAIL", "")
        or getattr(settings, "EMAIL_HOST_USER", "")
    )

    public_email = getattr(
        settings,
        "WORLDLINK_PUBLIC_EMAIL",
        getattr(settings, "EMAIL_HOST_USER", ""),
    )

    message = EmailMultiAlternatives(
        subject=subject,
        body=text,
        from_email=from_email,
        to=[enquiry.email],
        reply_to=[public_email] if public_email else None,
    )
    message.attach_alternative(html, "text/html")
    message.send(fail_silently=False)
    return True


def _beem_request(recipients, message):
    """
    Send one Beem API message to one or more recipients.

    Beem expects the message once at the top level, with recipient_id and
    dest_addr per recipient.
    """
    api_key = str(getattr(settings, "BEEM_API_KEY", "") or "").strip()
    secret_key = str(getattr(settings, "BEEM_SECRET_KEY", "") or "").strip()
    sender_id = str(getattr(settings, "BEEM_SENDER_ID", "WORLDLINK") or "WORLDLINK").strip()
    endpoint = str(
        getattr(settings, "BEEM_API_URL_SEND", "https://apisms.beem.africa/v1/send")
        or "https://apisms.beem.africa/v1/send"
    ).strip()
    timeout = int(getattr(settings, "BEEM_REQUEST_TIMEOUT", 20) or 20)

    if not api_key or not secret_key:
        raise RuntimeError("Beem API credentials are not configured.")

    payload = {
        "source_addr": sender_id,
        "encoding": 0,
        "schedule_time": "",
        "message": message,
        "recipients": recipients,
    }

    token = base64.b64encode(
        f"{api_key}:{secret_key}".encode("utf-8")
    ).decode("ascii")

    request = Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Basic {token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
            "User-Agent": "WorldLinkSecuritySystems/1.0",
        },
        method="POST",
    )

    try:
        with urlopen(request, timeout=timeout) as response:
            body = response.read().decode("utf-8", errors="replace")
            status_code = getattr(response, "status", 200)
    except HTTPError as exc:
        body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Beem returned HTTP {exc.code}: {body[:600]}"
        ) from exc
    except URLError as exc:
        raise RuntimeError(f"Could not reach Beem: {exc.reason}") from exc

    try:
        decoded: Any = json.loads(body) if body else {}
    except json.JSONDecodeError:
        decoded = {"raw": body}

    if not 200 <= int(status_code) < 300:
        raise RuntimeError(
            f"Beem returned HTTP {status_code}: {decoded}"
        )

    if (
        isinstance(decoded, dict)
        and "successful" in decoded
        and not decoded.get("successful")
    ):
        raise RuntimeError(f"Beem rejected the SMS request: {decoded}")

    logger.info(
        "Beem SMS accepted: status=%s response=%s",
        status_code,
        decoded,
    )

    return {
        "status_code": status_code,
        "json": decoded,
    }


def _send_customer_sms(enquiry):
    if not getattr(settings, "WORLDLINK_SEND_CUSTOMER_SMS", True):
        return False

    phone = normalize_phone_for_beem(enquiry.phone)
    if not phone:
        logger.warning(
            "Catalog enquiry %s: customer phone could not be normalized: %r",
            enquiry.pk,
            enquiry.phone,
        )
        return False

    reference = _enquiry_reference(enquiry)
    item_name = _item_name(enquiry)
    short_item = item_name if len(item_name) <= 48 else item_name[:45] + "..."
    first_name = (enquiry.name or "there").strip().split()[0]

    text = (
        f"Hi {first_name}. WorldLink received your enquiry for {short_item} "
        f"(Qty {enquiry.quantity}). Ref {reference}. We'll contact you shortly."
    )

    recipients = [
        {
            # Beem examples use simple numeric recipient IDs.
            "recipient_id": 1,
            "dest_addr": phone,
        }
    ]

    _beem_request(recipients, text)
    return True


def _send_owner_sms(enquiry):
    phones = _owner_phones()
    if not phones:
        logger.info(
            "Catalog enquiry %s: no WORLDLINK_ALERT_PHONES configured; owner SMS skipped.",
            enquiry.pk,
        )
        return False

    reference = _enquiry_reference(enquiry)
    item_name = _item_name(enquiry)
    short_item = item_name if len(item_name) <= 46 else item_name[:43] + "..."
    customer = (enquiry.name or "Customer").strip()
    short_customer = customer if len(customer) <= 24 else customer[:21] + "..."

    text = (
        f"New WorldLink shop enquiry {reference}: {short_customer}, "
        f"{enquiry.phone}, Qty {enquiry.quantity}, {short_item}. Check admin."
    )

    recipients = [
        {
            # Must be unique inside this API request.
            "recipient_id": index,
            "dest_addr": phone,
        }
        for index, phone in enumerate(phones, start=1)
    ]

    _beem_request(recipients, text)
    return True


def notify_catalog_enquiry(enquiry: CatalogEnquiry):
    """
    Notify WorldLink and the customer after a catalog enquiry is saved.

    Every channel is isolated. One failed notification does not block the
    other channels and never removes the saved enquiry.
    """
    # Make sure related products are available without relying on stale objects.
    enquiry = (
        CatalogEnquiry.objects
        .select_related("hardware_product", "software_product")
        .get(pk=enquiry.pk)
    )

    result = NotificationResult()

    try:
        result.owner_email_sent = _send_owner_email(enquiry)
    except Exception as exc:
        logger.exception(
            "Catalog enquiry %s: owner email failed.",
            enquiry.pk,
        )
        result.errors.append(f"owner_email: {exc}")

    try:
        result.customer_email_sent = _send_customer_email(enquiry)
    except Exception as exc:
        logger.exception(
            "Catalog enquiry %s: customer email failed.",
            enquiry.pk,
        )
        result.errors.append(f"customer_email: {exc}")

    try:
        result.owner_sms_sent = _send_owner_sms(enquiry)
    except Exception as exc:
        logger.exception(
            "Catalog enquiry %s: owner SMS failed.",
            enquiry.pk,
        )
        result.errors.append(f"owner_sms: {exc}")

    try:
        result.customer_sms_sent = _send_customer_sms(enquiry)
    except Exception as exc:
        logger.exception(
            "Catalog enquiry %s: customer SMS failed.",
            enquiry.pk,
        )
        result.errors.append(f"customer_sms: {exc}")

    logger.info(
        "Catalog enquiry %s notifications: owner_email=%s customer_email=%s owner_sms=%s customer_sms=%s errors=%s",
        enquiry.pk,
        result.owner_email_sent,
        result.customer_email_sent,
        result.owner_sms_sent,
        result.customer_sms_sent,
        len(result.errors),
    )

    return result
