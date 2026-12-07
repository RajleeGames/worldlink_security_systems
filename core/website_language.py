"""Public language routing and reviewed text translations."""
from contextvars import ContextVar
from django.conf import settings
from django.urls import NoReverseMatch, reverse
from django.utils import translation
from django.utils.functional import Promise
from django.db import OperationalError, ProgrammingError
from .language_phrases import PHRASES

_translations = ContextVar("worldlink_translations", default=None)
PUBLIC_NAMESPACES = {"pages", "catalog", "services", "products", "projects", "insights", "enquiries", "core"}
PRIVATE_PATHS = ("/warranty/", "/contact/success/", "/shop/basket/", "/shop/request/received/", "/shop/basket/data/")


def is_swahili():
    return (translation.get_language() or "en").split("-")[0] == "sw"


def normalize(value):
    return " ".join(str(value).split())


def translate_text(value):
    if not is_swahili() or value is None:
        return value
    from django.contrib.messages.storage.base import Message
    if isinstance(value, Message):
        value = str(value)
    if not isinstance(value, (str, Promise)):
        return value
    text = str(value)
    key = normalize(text)
    if not key:
        return value
    data = _translations.get()
    if data is None:
        data = {}
        try:
            from .models import WebsiteTranslation
            data = {source: sw for source, sw in WebsiteTranslation.objects.filter(is_active=True).exclude(swahili="").values_list("source", "swahili") if sw.strip()}
        except (OperationalError, ProgrammingError):
            # Fresh migration or unavailable database; bundled phrases still work.
            pass
        _translations.set(data)
    result = data.get(key, PHRASES.get(key))
    if result is not None:
        return str(result)
    prefix = "Your enquiry was received successfully. Reference: "
    if key.startswith(prefix):
        return "Ombi lako limepokelewa. Namba ya kumbukumbu: " + key[len(prefix):]
    # Common title format without changing product names or URL identifiers.
    if " | " in key:
        parts = key.split(" | ")
        translated = [data.get(p, PHRASES.get(p, p)) for p in parts]
        if translated != parts:
            return " | ".join(translated)
    return value


def campaign_value(campaign, field):
    value = getattr(campaign, field, "")
    if is_swahili():
        return getattr(campaign, field + "_sw", "") or translate_text(value)
    return value


def localize_form(form):
    if not is_swahili():
        return form
    for field in form.fields.values():
        if field.label:
            field.label = translate_text(field.label)
        if field.help_text:
            field.help_text = translate_text(field.help_text)
        if "placeholder" in field.widget.attrs:
            field.widget.attrs["placeholder"] = translate_text(field.widget.attrs["placeholder"])
        # Keep submitted values, model choices and validation intact.
        from django import forms
        if isinstance(field, forms.ChoiceField) and not isinstance(field, forms.ModelChoiceField):
            def translated_choices(choices):
                return [(key, translated_choices(label) if isinstance(label, (list, tuple)) else translate_text(label)) for key, label in choices]
            field.choices = translated_choices(field.choices)
        field.error_messages = {key: translate_text(value) for key, value in field.error_messages.items()}
    return form


class WebsiteLanguageMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        token = _translations.set(None)
        try:
            response = self.get_response(request)
            if request.path_info.startswith("/sw/") and not getattr(settings, "WORLDLINK_SWAHILI_INDEXABLE", False):
                # Do not advertise incomplete language variants to search engines.
                if "noindex" not in response.get("X-Robots-Tag", ""):
                    response["X-Robots-Tag"] = "noindex, follow"
            return response
        finally:
            _translations.reset(token)


def language_context(request):
    match = getattr(request, "resolver_match", None)
    sw = is_swahili()
    paths = {"en": "/", "sw": "/sw/"}
    available = False
    if match and match.namespace.split(":")[0] in PUBLIC_NAMESPACES:
        try:
            for language in ("en", "sw"):
                with translation.override(language):
                    paths[language] = reverse(match.view_name, args=match.args or None, kwargs=match.kwargs or None)
            available = paths["en"] != paths["sw"]
        except NoReverseMatch:
            paths = {"en": "/", "sw": "/sw/"}
    query = request.META.get("QUERY_STRING", "")
    # Preserve filters and comparison selections on the same route, not a private POST payload.
    suffix = "?" + query if available and query else ""
    private = any(paths["en"].startswith(prefix) for prefix in PRIVATE_PATHS)
    return {
        "wl_language": "sw" if sw else "en",
        "wl_en_url": paths["en"] + suffix,
        "wl_sw_url": paths["sw"] + suffix,
        "wl_en_path": paths["en"], "wl_sw_path": paths["sw"],
        "wl_language_available": available,
        "wl_hreflang": available and not private and not query and request.method in ("GET", "HEAD") and getattr(settings, "WORLDLINK_SWAHILI_INDEXABLE", False),
        "wl_sw_indexable": getattr(settings, "WORLDLINK_SWAHILI_INDEXABLE", False),
    }
