from django.contrib import messages
from django.core.validators import validate_email
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.utils.http import url_has_allowed_host_and_scheme
from django.views.decorators.http import require_POST

from core.models import NewsletterSubscriber


@require_POST
def newsletter_subscribe(
    request: HttpRequest,
) -> HttpResponse:
    email = str(
        request.POST.get(
            "email",
            "",
        )
        or ""
    ).strip().lower()

    source = str(
        request.POST.get(
            "source",
            "website",
        )
        or "website"
    ).strip()

    # Prevent values longer than the model field.
    source = source[:40] or "website"

    redirect_to = request.META.get(
        "HTTP_REFERER",
        "/",
    )

    if not url_has_allowed_host_and_scheme(redirect_to, allowed_hosts={request.get_host()}, require_https=request.is_secure()):
        redirect_to = "/"

    if not email:
        messages.error(
            request,
            "Please enter your email address.",
        )

        return redirect(
            redirect_to,
        )

    try:
        validate_email(
            email,
        )

    except Exception:
        messages.error(
            request,
            "Please enter a valid email address.",
        )

        return redirect(
            redirect_to,
        )

    subscriber, created = (
        NewsletterSubscriber.objects.get_or_create(
            email=email,
            defaults={
                "source": source,
                "is_active": True,
            },
        )
    )

    if created:
        messages.success(
            request,
            "Thank you for subscribing.",
        )

        return redirect(
            redirect_to,
        )

    changed = False

    if not subscriber.is_active:
        subscriber.is_active = True
        changed = True

    if source and subscriber.source != source:
        subscriber.source = source
        changed = True

    if changed:
        subscriber.save(
            update_fields=[
                "source",
                "is_active",
                "updated_at",
            ]
        )

    messages.success(
        request,
        "You're already subscribed. Thank you.",
    )

    return redirect(
        redirect_to,
    )