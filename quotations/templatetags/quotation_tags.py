from decimal import Decimal, InvalidOperation

from django import template


register = template.Library()


@register.filter
def money(value, currency="TZS"):
    try:
        amount = Decimal(value or 0)
    except (InvalidOperation, TypeError, ValueError):
        amount = Decimal("0")

    formatted = f"{amount:,.0f}"
    if str(currency).upper() == "TZS":
        return f"{formatted}/="
    return f"{currency} {formatted}"


@register.filter
def plain_number(value):
    """Display 4.00 as 4 while preserving a real fractional quantity."""
    try:
        number = Decimal(value or 0)
    except (InvalidOperation, TypeError, ValueError):
        return "0"

    if number == number.to_integral_value():
        return f"{number:,.0f}"

    text = format(number.normalize(), "f")
    whole, dot, fraction = text.partition(".")
    whole = f"{Decimal(whole):,.0f}"
    return f"{whole}{dot}{fraction}" if dot else whole
