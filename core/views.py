from django.contrib import messages
from django.core.validators import validate_email
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect
from django.views.decorators.http import require_POST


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

    if not email:
        messages.error(
            request,
            "Please enter your email address.",
        )
        return redirect(
            request.META.get(
                "HTTP_REFERER",
                "/",
            )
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
            request.META.get(
                "HTTP_REFERER",
                "/",
            )
        )

    # Temporary safe behaviour until the newsletter model is added.
    # The form will work without crashing the public website.
    messages.success(
        request,
        "Thank you. Your email has been received.",
    )

    return redirect(
        request.META.get(
            "HTTP_REFERER",
            "/",
        )
    )