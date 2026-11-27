from django import template

register = template.Library()


@register.filter
def amount_with_spaces(value):
    return format(value, ',').replace(',', ' ')
