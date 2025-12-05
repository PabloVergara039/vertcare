from django import template

register = template.Library()

@register.filter
def index(dictionary, key):
    """
    Template filter para acceder a un diccionario por clave
    Uso: {{ mi_dict|index:mi_key }}
    """
    if isinstance(dictionary, dict):
        return dictionary.get(int(key) if str(key).isdigit() else key, 0)
    return 0
