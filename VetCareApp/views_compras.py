"""
Vistas para el proceso de compra y facturación
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db import transaction
from django.http import HttpResponse
from decimal import Decimal
from VetCareApp.models import ProductoInventario, Venta, DetalleVenta
from VetCareApp.utils_facturacion import (
    generar_pdf_boleta_factura,
    enviar_pdf_por_email,
    generar_numero_documento
)


@login_required
def comprar_producto(request, producto_id):
    """
    Vista para iniciar el proceso de compra de un producto
    """
    producto = get_object_or_404(ProductoInventario, id=producto_id, activo=True)
    
    # Verificar stock
    if producto.stock <= 0:
        messages.error(request, 'Producto sin stock disponible.')
        return redirect('detalle_producto', producto_id=producto_id)
    
    if request.method == 'POST':
        cantidad = int(request.POST.get('cantidad', 1))
        
        # Validar cantidad
        if cantidad <= 0:
            messages.error(request, 'Cantidad inválida.')
            return redirect('detalle_producto', producto_id=producto_id)
        
        if cantidad > producto.stock:
            messages.error(request, f'Solo hay {producto.stock} unidades disponibles.')
            return redirect('detalle_producto', producto_id=producto_id)
        
        # Guardar en sesión y redirigir a checkout
        request.session['carrito_temp'] = {
            'producto_id': producto.id,
            'cantidad': cantidad
        }
        
        return redirect('checkout')
    
    context = {
        'producto': producto
    }
    return render(request, 'VetCareApp/compras/comprar.html', context)


@login_required
def checkout(request):
    """
    Vista de checkout: elegir boleta/factura y método de pago
    """
    # Obtener datos de la sesión
    carrito_temp = request.session.get('carrito_temp')
    
    if not carrito_temp:
        messages.warning(request, 'No hay productos en el carrito.')
        return redirect('tienda')
    
    producto = get_object_or_404(ProductoInventario, id=carrito_temp['producto_id'])
    cantidad = carrito_temp['cantidad']
    
    # Calcular totales
    subtotal = producto.precio_venta * cantidad
    iva = subtotal * Decimal('0.19')  # 19% IVA
    total = subtotal + iva
    
    if request.method == 'POST':
        tipo_documento = request.POST.get('tipo_documento')
        metodo_pago = request.POST.get('metodo_pago')
        
        if not tipo_documento or not metodo_pago:
            messages.error(request, 'Debe completar todos los campos.')
            return redirect('checkout')
        
        # Procesar la compra
        return procesar_compra(request, producto, cantidad, tipo_documento, metodo_pago, subtotal, iva, total)
    
    context = {
        'producto': producto,
        'cantidad': cantidad,
        'subtotal': subtotal,
        'iva': iva,
        'total': total,
    }
    return render(request, 'VetCareApp/compras/checkout.html', context)


@login_required
@transaction.atomic
def procesar_compra(request, producto, cantidad, tipo_documento, metodo_pago, subtotal, iva, total):
    """
    Procesa la compra, genera PDF y envía email
    """
    try:
        # Verificar stock nuevamente
        if producto.stock < cantidad:
            messages.error(request, 'Stock insuficiente.')
            return redirect('tienda')
        
        # Generar número de documento
        numero_documento = generar_numero_documento(tipo_documento)
        
        # Crear la venta
        venta = Venta.objects.create(
            numero_documento=numero_documento,
            tipo_documento=tipo_documento,
            cliente=request.user,
            subtotal=subtotal,
            descuento=Decimal('0'),
            iva=iva,
            total=total,
            metodo_pago=metodo_pago,
            vendedor=request.user,  # Por ahora el cliente es el vendedor
        )
        
        # Crear detalle de venta
        DetalleVenta.objects.create(
            venta=venta,
            producto=producto,
            descripcion=producto.nombre,
            cantidad=cantidad,
            precio_unitario=producto.precio_venta,
            subtotal=subtotal
        )
        
        # Actualizar stock
        producto.stock -= cantidad
        producto.save()
        
        # Generar PDF
        pdf_buffer = generar_pdf_boleta_factura(venta)
        
        # Enviar por email
        try:
            enviar_pdf_por_email(venta, pdf_buffer)
            mensaje_email = ' Se ha enviado una copia a su email.'
        except Exception as e:
            mensaje_email = f' No se pudo enviar el email: {str(e)}'
        
        # Limpiar sesión
        if 'carrito_temp' in request.session:
            del request.session['carrito_temp']
        
        # Mensaje de éxito
        messages.success(
            request,
            f'¡Compra realizada exitosamente! {venta.get_tipo_documento_display()} N° {venta.numero_documento}.{mensaje_email}'
        )
        
        # Redirigir a página de confirmación
        return redirect('confirmacion_compra', venta_id=venta.id)
        
    except Exception as e:
        messages.error(request, f'Error al procesar la compra: {str(e)}')
        return redirect('tienda')


@login_required
def confirmacion_compra(request, venta_id):
    """
    Página de confirmación de compra
    """
    venta = get_object_or_404(Venta, id=venta_id, cliente=request.user)
    
    context = {
        'venta': venta,
    }
    return render(request, 'VetCareApp/compras/confirmacion.html', context)


@login_required
def descargar_pdf_compra(request, venta_id):
    """
    Permite descargar el PDF de la boleta/factura
    """
    venta = get_object_or_404(Venta, id=venta_id, cliente=request.user)
    
    # Generar PDF
    pdf_buffer = generar_pdf_boleta_factura(venta)
    
    # Retornar como descarga
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="{venta.tipo_documento}_{venta.numero_documento}.pdf"'
    
    return response


@login_required
def mis_compras(request):
    """
    Lista de compras del usuario
    """
    compras = Venta.objects.filter(cliente=request.user).order_by('-fecha')
    
    context = {
        'compras': compras,
    }
    return render(request, 'VetCareApp/compras/mis_compras.html', context)
