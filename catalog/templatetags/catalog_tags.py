from decimal import Decimal, InvalidOperation

from django import template

register = template.Library()


@register.filter
def tzs(value):
    """
    Format a number like: TZS 450,000
    """
    if value in (None, ""):
        return ""

    try:
        amount = Decimal(str(value))
    except (InvalidOperation, TypeError, ValueError):
        return str(value)

    return f"TZS {amount:,.0f}"
