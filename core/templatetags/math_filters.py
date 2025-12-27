from django import template

register = template.Library()

@register.filter
def sub(value, arg):
    """
    Тарҳ кардани arg аз value
    Масалан: {{ 10|sub:3 }} → 7
    """
    try:
        return int(value) - int(arg)
    except (ValueError, TypeError):
        try:
            return float(value) - float(arg)
        except (ValueError, TypeError):
            return value  # агар натавонист, ҳамон арзиши аввалро баргардон