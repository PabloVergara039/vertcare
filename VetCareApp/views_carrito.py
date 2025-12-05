"""
Vistas para el sistema de carrito de compras
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.utils import timezone
from decimal import Decimal
from .models import ProductoInventario, Carrito, CarritoItem, Venta, DetalleVenta
import random
import string


def generar_numero_documento():
    """Genera un número de documento único"""
    timestamp = str(int(timezone.now().timestamp()))
    random_str = ''.join(random.choices(string.digits, k=4))
    return f"DOC{timestamp[-6:]}{random_str}"


@login_required
def agregar_al_carrito(request, producto_id):
    """Agregar un producto al carrito"""
    producto = get_object_or_404(ProductoInventario, id=producto_id, activo=True)
    
    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 1))
        
        # Validar stock disponible
        if cantidad > producto.stock:
            messages.error(request, f'Solo hay {producto.stock} unidades disponibles de {producto.nombre}')
            return redirect('detalle_producto', producto_id=producto_id)
        
        # Obtener o crear el carrito del usuario
        carrito, created = Carrito.objects.get_or_create(usuario=request.user)
        
        # Obtener o crear el item en el carrito
        item, created = CarritoItem.objects.get_or_create(
            carrito=carrito,
            producto=producto,
            defaults={'cantidad': cantidad}
        )
        
        if not created:
            # Si el item ya existe, actualizar cantidad
            nueva_cantidad = item.cantidad + cantidad
            if nueva_cantidad > producto.stock:
                messages.error(request, f'No puedes agregar más de {producto.stock} unidades de {producto.nombre}')
                return redirect('detalle_producto', producto_id=producto_id)
            item.cantidad = nueva_cantidad
            item.save()
            messages.success(request, f'Se actualizó la cantidad de {producto.nombre} en tu carrito')
        else:
            messages.success(request, f'¡{producto.nombre} agregado al carrito!')
        
        return redirect('ver_carrito')
    
    return redirect('detalle_producto', producto_id=producto_id)


@login_required
def ver_carrito(request):
    """Ver el carrito de compras"""
    try:
        carrito = Carrito.objects.prefetch_related('items__producto').get(usuario=request.user)
    except Carrito.DoesNotExist:
        carrito = None
    
    context = {
        'carrito': carrito,
    }
    return render(request, 'VetCareApp/carrito/ver_carrito.html', context)


@login_required
def actualizar_cantidad_carrito(request, item_id):
    """Actualizar la cantidad de un item en el carrito"""
    item = get_object_or_404(CarritoItem, id=item_id, carrito__usuario=request.user)
    
    if request.method == 'POST':
        accion = request.POST.get('accion')
        
        if accion == 'incrementar':
            if item.cantidad < item.producto.stock:
                item.cantidad += 1
                item.save()
                messages.success(request, 'Cantidad actualizada')
            else:
                messages.error(request, f'Stock máximo alcanzado ({item.producto.stock} unidades)')
        
        elif accion == 'decrementar':
            if item.cantidad > 1:
                item.cantidad -= 1
                item.save()
                messages.success(request, 'Cantidad actualizada')
            else:
                messages.warning(request, 'La cantidad mínima es 1. Usa el botón de eliminar si deseas quitar el producto.')
        
        else:
            # Cambio manual de cantidad
            try:
                nueva_cantidad = int(request.POST.get('cantidad', 1))
                if nueva_cantidad < 1:
                    messages.error(request, 'La cantidad debe ser al menos 1')
                elif nueva_cantidad > item.producto.stock:
                    messages.error(request, f'Stock máximo: {item.producto.stock} unidades')
                else:
                    item.cantidad = nueva_cantidad
                    item.save()
                    messages.success(request, 'Cantidad actualizada')
            except ValueError:
                messages.error(request, 'Cantidad inválida')
    
    return redirect('ver_carrito')


@login_required
def eliminar_del_carrito(request, item_id):
    """Eliminar un item del carrito"""
    item = get_object_or_404(CarritoItem, id=item_id, carrito__usuario=request.user)
    
    if request.method == 'POST':
        producto_nombre = item.producto.nombre
        item.delete()
        messages.success(request, f'{producto_nombre} eliminado del carrito')
    
    return redirect('ver_carrito')


@login_required
def vaciar_carrito(request):
    """Vaciar todo el carrito"""
    if request.method == 'POST':
        try:
            carrito = Carrito.objects.get(usuario=request.user)
            carrito.vaciar()
            messages.success(request, 'Carrito vaciado exitosamente')
        except Carrito.DoesNotExist:
            pass
    
    return redirect('ver_carrito')


@login_required
def procesar_compra(request):
    """Mostrar página de checkout y procesar la compra"""
    try:
        carrito = Carrito.objects.prefetch_related('items__producto').get(usuario=request.user)
    except Carrito.DoesNotExist:
        messages.error(request, 'Tu carrito está vacío')
        return redirect('tienda')
    
    if not carrito.items.exists():
        messages.error(request, 'Tu carrito está vacío')
        return redirect('tienda')
    
    # Verificar stock antes de mostrar el checkout
    items_sin_stock = []
    for item in carrito.items.all():
        if item.cantidad > item.producto.stock:
            items_sin_stock.append(f'{item.producto.nombre} (disponible: {item.producto.stock})')
    
    if items_sin_stock:
        messages.error(request, f'Productos sin stock suficiente: {", ".join(items_sin_stock)}')
        return redirect('ver_carrito')
    
    if request.method == 'POST':
        return confirmar_compra(request, carrito)
    
    # Calcular totales
    subtotal = carrito.get_total()
    iva = subtotal * Decimal('0.19')
    total = subtotal + iva
    
    context = {
        'carrito': carrito,
        'subtotal': subtotal,
        'iva': iva,
        'total': total,
    }
    return render(request, 'VetCareApp/carrito/procesar_compra.html', context)


@transaction.atomic
def confirmar_compra(request, carrito):
    """Confirmar y procesar la compra (actualizar stock y crear venta)"""
    tipo_documento = request.POST.get('tipo_documento', 'boleta')
    metodo_pago = request.POST.get('metodo_pago', 'efectivo')
    observaciones = request.POST.get('observaciones', '')
    
    # Calcular totales
    subtotal = carrito.get_total()
    iva = subtotal * Decimal('0.19')
    total = subtotal + iva
    
    # Verificar stock nuevamente
    for item in carrito.items.all():
        if item.cantidad > item.producto.stock:
            messages.error(request, f'Stock insuficiente para {item.producto.nombre}')
            return redirect('ver_carrito')
    
    # Crear la venta
    venta = Venta.objects.create(
        numero_documento=generar_numero_documento(),
        tipo_documento=tipo_documento,
        cliente=request.user,
        subtotal=subtotal,
        iva=iva,
        total=total,
        metodo_pago=metodo_pago,
        vendedor=request.user,  # En este caso el cliente se auto-atiende
        observaciones=observaciones
    )
    
    # Crear detalles de venta y actualizar stock
    for item in carrito.items.all():
        # Crear detalle de venta
        DetalleVenta.objects.create(
            venta=venta,
            producto=item.producto,
            descripcion=item.producto.nombre,
            cantidad=item.cantidad,
            precio_unitario=item.producto.precio_venta,
            subtotal=item.get_subtotal()
        )
        
        # ⭐ ACTUALIZAR STOCK ⭐
        producto = item.producto
        producto.stock -= item.cantidad
        producto.save()
    
    # Vaciar el carrito
    carrito.vaciar()
    
    messages.success(request, f'¡Compra realizada exitosamente! Número de documento: {venta.numero_documento}')
    return redirect('historial_compras')


@login_required
def historial_compras(request):
    """Ver historial de compras del usuario"""
    compras = Venta.objects.filter(cliente=request.user).prefetch_related('detalles__producto').order_by('-fecha')
    
    context = {
        'compras': compras,
    }
    return render(request, 'VetCareApp/compras/historial.html', context)
