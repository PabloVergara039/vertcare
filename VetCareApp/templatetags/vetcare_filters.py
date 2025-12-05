"""
Template filters personalizados para VetCare
"""
from django import template

register = template.Library()


@register.filter(name='precio_chileno')
def precio_chileno(value):
    """
    Formatea un precio en formato chileno: $12.000
    Sin decimales, con punto como separador de miles
    
    Uso en templates: {{ producto.precio_venta|precio_chileno }}
    """
    try:
        # Convertir a entero para eliminar decimales
        valor = int(float(value))
        # Formatear con coma como separador de miles
        precio_formateado = f"{valor:,}"
        # Reemplazar coma por punto (formato chileno)
        precio_formateado = precio_formateado.replace(',', '.')
        # Agregar símbolo de pesos
        return f"${precio_formateado}"
    except (ValueError, TypeError):
        return value


@register.filter(name='precio_clp')
def precio_clp(value):
    """
    Formatea un precio con CLP: CLP 12.000
    
    Uso en templates: {{ producto.precio_venta|precio_clp }}
    """
    try:
        valor = int(float(value))
        precio_formateado = f"{valor:,}".replace(',', '.')
        return f"CLP {precio_formateado}"
    except (ValueError, TypeError):
        return value
