from django import template
from core.company import COMPANY

register = template.Library()


@register.simple_tag
def company_info():
    return COMPANY
