from django import template
from django.utils.safestring import SafeString
from core.website_language import translate_text, campaign_value, localize_form

register = template.Library()


@register.filter
def wl_t(value):
    return translate_text(value)


@register.filter
def wl_campaign(campaign, field):
    return campaign_value(campaign, field)


@register.filter
def wl_field(value):
    # BoundField instances retain submitted values; translate display labels only.
    form = getattr(value, "form", None)
    if form is not None and hasattr(form, "fields"):
        localize_form(form)
        if hasattr(value, "label"):
            value.label = translate_text(value.label)
    elif hasattr(value, "fields"):
        localize_form(value)
    return value
