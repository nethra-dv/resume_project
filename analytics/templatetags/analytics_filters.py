from django import template

register = template.Library()

@register.filter
def get_item(dictionary, key):
    """Allow dict[key] access in Django templates: {{ row|get_item:col }}"""
    if isinstance(dictionary, dict):
        return dictionary.get(key, "")
    return ""
