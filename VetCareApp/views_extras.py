"""
Vistas adicionales para VetCare - Sistema completo de adopción, chat, citas y compras
Estas vistas se deben integrar al archivo views.py principal
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.core.mail import EmailMessage
from django.conf import settings
from django.http import HttpResponse, JsonResponse
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, timedelta
from .models import (
    Usuario, Mascota, MascotaAdopcion, SolicitudAdopcion,
    Chat, Mensaje, Cita, Servicio, Venta, DetalleVenta
)
from .forms import (
    MascotaAdopcionForm, SolicitudAdopcionForm, MascotaForm,
    CitaForm, MensajeForm, EditarPerfilForm
)
from .utils_pdf import GeneradorPDF


# NOTA: Estas funciones auxiliares ya existen en views.py
# def es_veterinario(user):
#     return user.rol == 'veterinario'
# def es_admin(user):
#     return user.rol == 'admin'
# def es_cliente(user):
#     return user.rol == 'cliente'


# ==================== SISTEMA DE ADOPCIÓN ====================
@login_required
def lista_adopciones(request):
    """Lista de mascotas disponibles para adopción"""
    mascotas = MascotaAdopcion.objects.filter(estado='disponible').order_by('-fecha_ingreso')
    
    # Filtros
    especie = request.GET.get('especie')
    tamano = request.GET.get('tamano')
    
    if especie:
        mascotas = mascotas.filter(especie=especie)
    if tamano:
        mascotas = mascotas.filter(tamano=tamano)
    
    context = {
        'mascotas': mascotas,
        'especies': MascotaAdopcion.ESPECIES,
        'tamanos': MascotaAdopcion.TAMANOS,
    }
    return render(request, 'VetCareApp/adopcion/lista.html', context)


@login_required
def detalle_adopcion(request, mascota_id):
    """Detalle completo de una mascota en adopción"""
    mascota = get_object_or_404(MascotaAdopcion, id=mascota_id)
    
    # Verificar si el usuario ya tiene una solicitud pendiente
    solicitud_existente = None
    if request.user.rol == 'cliente':
        solicitud_existente = SolicitudAdopcion.objects.filter(
            mascota=mascota,
            solicitante=request.user,
            estado__in=['pendiente', 'en_revision']
        ).first()
    
    context = {
        'mascota': mascota,
        'solicitud_existente': solicitud_existente,
    }
    return render(request, 'VetCareApp/adopcion/detalle.html', context)


@login_required
def solicitar_adopcion(request, mascota_id):
    """Formulario completo para solicitar adopción"""
    if request.user.rol != 'cliente':
        messages.error(request, 'Solo los clientes pueden solicitar adopciones.')
        return redirect('lista_adopciones')
    
    mascota = get_object_or_404(MascotaAdopcion, id=mascota_id, estado='disponible')
    
    # Verificar si ya tiene solicitud pendiente
    solicitud_existente = SolicitudAdopcion.objects.filter(
        mascota=mascota,
        solicitante=request.user,
        estado__in=['pendiente', 'en_revision']
    ).first()
    
    if solicitud_existente:
        messages.warning(request, 'Ya tienes una solicitud pendiente para esta mascota.')
        return redirect('detalle_adopcion', mascota_id=mascota.id)
    
    if request.method == 'POST':
        form = SolicitudAdopcionForm(request.POST)
        if form.is_valid():
            solicitud = form.save(commit=False)
            solicitud.mascota = mascota
            solicitud.solicitante = request.user
            solicitud.save()
            
            # Actualizar estado de la mascota
            mascota.estado = 'en_proceso'
            mascota.save()
            
            messages.success(request, '¡Tu solicitud ha sido enviada exitosamente!')
            return redirect('mis_solicitudes_adopcion')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = SolicitudAdopcionForm(initial={
            'telefono_contacto': request.user.telefono,
            'email_contacto': request.user.email,
            'direccion_completa': request.user.direccion,
        })
    
    context = {
        'form': form,
        'mascota': mascota,
    }
    return render(request, 'VetCareApp/adopcion/solicitar.html', context)


@login_required
def mis_solicitudes_adopcion(request):
    """Lista de solicitudes del cliente"""
    if request.user.rol != 'cliente':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    solicitudes = SolicitudAdopcion.objects.filter(
        solicitante=request.user
    ).order_by('-fecha_solicitud')
    
    context = {'solicitudes': solicitudes}
    return render(request, 'VetCareApp/adopcion/mis_solicitudes.html', context)


@login_required
def gestionar_adopciones(request):
    """Panel de veterinarios para gestionar adopciones"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    # Mascotas disponibles
    mascotas = MascotaAdopcion.objects.filter(
        estado='disponible'
    ).order_by('-fecha_ingreso')
    
    # Todas las solicitudes
    solicitudes = SolicitudAdopcion.objects.all().order_by('-fecha_solicitud')
    
    # Solicitudes pendientes (count)
    solicitudes_pendientes = SolicitudAdopcion.objects.filter(
        estado__in=['pendiente', 'en_revision']
    ).count()
    
    # Mascotas adoptadas
    mascotas_adoptadas = MascotaAdopcion.objects.filter(
        estado='adoptado'
    ).order_by('-fecha_adopcion')
    
    # Count de adoptadas
    adoptadas = mascotas_adoptadas.count()
    
    context = {
        'mascotas': mascotas,
        'solicitudes': solicitudes,
        'solicitudes_pendientes': solicitudes_pendientes,
        'mascotas_adoptadas': mascotas_adoptadas,
        'adoptadas': adoptadas,
    }
    return render(request, 'VetCareApp/adopcion/gestionar.html', context)


@login_required
def agregar_mascota_adopcion(request):
    """Veterinarios agregan mascotas en adopción"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    if request.method == 'POST':
        form = MascotaAdopcionForm(request.POST, request.FILES)
        if form.is_valid():
            mascota = form.save(commit=False)
            mascota.veterinario_encargado = request.user
            mascota.save()
            messages.success(request, f'¡Mascota {mascota.nombre} agregada exitosamente!')
            return redirect('gestionar_adopciones')
    else:
        form = MascotaAdopcionForm()
    
    context = {'form': form}
    return render(request, 'VetCareApp/adopcion/agregar_mascota.html', context)


@login_required
@login_required
def editar_mascota_adopcion(request, mascota_id):
    """Editar mascota en adopción"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    mascota = get_object_or_404(MascotaAdopcion, id=mascota_id)
    
    if request.method == 'POST':
        form = MascotaAdopcionForm(request.POST, request.FILES, instance=mascota)
        if form.is_valid():
            form.save()
            messages.success(request, f'Mascota {mascota.nombre} actualizada.')
            return redirect('gestionar_adopciones')
    else:
        form = MascotaAdopcionForm(instance=mascota)
    
    context = {
        'form': form,
        'mascota': mascota,
    }
    return render(request, 'VetCareApp/adopcion/editar_mascota.html', context)


@login_required
def revisar_solicitud_adopcion(request, solicitud_id):
    """Revisar y aprobar/rechazar solicitud"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    solicitud = get_object_or_404(SolicitudAdopcion, id=solicitud_id)
    
    if request.method == 'POST':
        accion = request.POST.get('accion')
        observaciones = request.POST.get('observaciones', '')
        
        solicitud.veterinario_revisor = request.user
        solicitud.fecha_revision = timezone.now()
        solicitud.observaciones_veterinario = observaciones
        
        if accion == 'aprobar':
            solicitud.estado = 'aprobada'
            solicitud.fecha_respuesta = timezone.now()
            solicitud.mascota.estado = 'adoptada'
            solicitud.mascota.fecha_adopcion = timezone.now()
            solicitud.mascota.save()
            messages.success(request, f'¡Solicitud aprobada!')
        
        elif accion == 'rechazar':
            motivo_rechazo = request.POST.get('motivo_rechazo', '')
            solicitud.estado = 'rechazada'
            solicitud.fecha_respuesta = timezone.now()
            solicitud.motivo_rechazo = motivo_rechazo
            solicitud.mascota.estado = 'disponible'
            solicitud.mascota.save()
            messages.info(request, 'Solicitud rechazada.')
        
        solicitud.save()
        return redirect('gestionar_adopciones')
    
    context = {'solicitud': solicitud}
    return render(request, 'VetCareApp/adopcion/revisar_solicitud.html', context)


# ==================== SISTEMA DE CHAT ====================
@login_required
@login_required
def lista_chats(request):
    """Lista de chats del usuario"""
    if request.user.rol == 'cliente':
        chats = Chat.objects.filter(cliente=request.user, activo=True).order_by('-fecha_ultimo_mensaje')
        # Veterinarios disponibles para iniciar chat
        veterinarios = Usuario.objects.filter(rol='veterinario', activo=True)
    elif request.user.rol == 'veterinario':
        chats = Chat.objects.filter(veterinario=request.user, activo=True).order_by('-fecha_ultimo_mensaje')
        veterinarios = None
    else:
        messages.error(request, 'Los administradores no tienen acceso al sistema de chat.')
        return redirect('home')
    
    context = {
        'chats': chats,
        'veterinarios': veterinarios,
    }
    return render(request, 'VetCareApp/chat/lista.html', context)


@login_required
def ver_chat(request, chat_id):
    """Ver mensajes de un chat específico"""
    chat = get_object_or_404(Chat, id=chat_id)
    
    # Verificar permisos
    if request.user.rol == 'cliente' and chat.cliente != request.user:
        messages.error(request, 'No tienes permiso para ver este chat.')
        return redirect('lista_chats')
    elif request.user.rol == 'veterinario' and chat.veterinario != request.user:
        messages.error(request, 'No tienes permiso para ver este chat.')
        return redirect('lista_chats')
    
    # Marcar mensajes como leídos
    if request.user.rol == 'cliente':
        mensajes_no_leidos = chat.mensajes.filter(remitente=chat.veterinario, leido=False)
    else:
        mensajes_no_leidos = chat.mensajes.filter(remitente=chat.cliente, leido=False)
    
    for mensaje in mensajes_no_leidos:
        mensaje.marcar_como_leido()
    
    mensajes = chat.mensajes.all().order_by('fecha_envio')
    
    if request.method == 'POST':
        form = MensajeForm(request.POST, request.FILES)
        if form.is_valid():
            mensaje = form.save(commit=False)
            mensaje.chat = chat
            mensaje.remitente = request.user
            mensaje.save()
            
            # Actualizar fecha del último mensaje del chat
            chat.fecha_ultimo_mensaje = timezone.now()
            chat.save()
            
            return redirect('ver_chat', chat_id=chat.id)
    else:
        form = MensajeForm()
    
    context = {
        'chat': chat,
        'mensajes': mensajes,
        'form': form,
    }
    return render(request, 'VetCareApp/chat/ver.html', context)


@login_required
def iniciar_chat(request, veterinario_id):
    """Iniciar un nuevo chat con un veterinario"""
    if request.user.rol != 'cliente':
        messages.error(request, 'Solo los clientes pueden iniciar chats con veterinarios.')
        return redirect('home')
    
    veterinario = get_object_or_404(Usuario, id=veterinario_id, rol='veterinario')
    
    # Verificar si ya existe un chat
    chat, created = Chat.objects.get_or_create(
        cliente=request.user,
        veterinario=veterinario
    )
    
    if created:
        messages.success(request, f'Chat iniciado con {veterinario.get_full_name()}.')
    
    return redirect('ver_chat', chat_id=chat.id)


# ==================== GESTIÓN DE MASCOTAS (VETERINARIOS) ====================
@login_required
def agregar_mascota(request):
    """Veterinarios agregan mascotas de clientes"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    if request.method == 'POST':
        form = MascotaForm(request.POST, request.FILES)
        if form.is_valid():
            mascota = form.save()
            messages.success(request, f'Mascota {mascota.nombre} agregada exitosamente.')
            return redirect('lista_mascotas')
    else:
        form = MascotaForm()
    
    context = {'form': form}
    return render(request, 'VetCareApp/mascotas/agregar.html', context)


@login_required
def editar_mascota(request, mascota_id):
    """Editar información de mascota"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    mascota = get_object_or_404(Mascota, id=mascota_id)
    
    if request.method == 'POST':
        form = MascotaForm(request.POST, request.FILES, instance=mascota)
        if form.is_valid():
            form.save()
            messages.success(request, f'Mascota {mascota.nombre} actualizada.')
            return redirect('detalle_mascota', mascota_id=mascota.id)
    else:
        form = MascotaForm(instance=mascota)
    
    context = {
        'form': form,
        'mascota': mascota,
    }
    return render(request, 'VetCareApp/mascotas/editar.html', context)


# ==================== AGENDAMIENTO DE CITAS ====================
@login_required
def agendar_cita(request):
    """Formulario para agendar citas"""
    if request.user.rol != 'cliente':
        messages.error(request, 'Solo los clientes pueden agendar citas.')
        return redirect('home')
    
    if request.method == 'POST':
        form = CitaForm(request.POST)
        if form.is_valid():
            cita = form.save()
            messages.success(request, f'Cita agendada para {cita.fecha_hora.strftime("%d/%m/%Y %H:%M")}.')
            return redirect('mis_citas')
    else:
        form = CitaForm()
        # Filtrar solo las mascotas del cliente
        form.fields['mascota'].queryset = Mascota.objects.filter(propietario=request.user, activo=True)
        form.fields['veterinario'].queryset = Usuario.objects.filter(rol='veterinario', activo=True)
        form.fields['servicio'].queryset = Servicio.objects.filter(activo=True)
    
    context = {'form': form}
    return render(request, 'VetCareApp/citas/agendar.html', context)


# ==================== PERFIL ====================
@login_required
def editar_perfil(request):
    """Editar perfil del usuario"""
    if request.method == 'POST':
        form = EditarPerfilForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil actualizado exitosamente.')
            return redirect('mi_perfil')
    else:
        form = EditarPerfilForm(instance=request.user)
    
    context = {'form': form}
    return render(request, 'VetCareApp/perfil/editar.html', context)


# ==================== COMPRAS Y FACTURACIÓN ====================
@login_required
def historial_compras(request):
    """Historial de compras del cliente"""
    if request.user.rol != 'cliente':
        messages.error(request, 'Acceso denegado.')
        return redirect('home')
    
    compras = Venta.objects.filter(cliente=request.user).order_by('-fecha')
    
    context = {'compras': compras}
    return render(request, 'VetCareApp/compras/historial.html', context)


@login_required
def generar_pdf_compra(request, venta_id):
    """Generar y descargar PDF de una compra"""
    venta = get_object_or_404(Venta, id=venta_id)
    
    # Verificar permisos
    if request.user.rol == 'cliente' and venta.cliente != request.user:
        messages.error(request, 'No tienes permiso para ver esta compra.')
        return redirect('historial_compras')
    
    detalles = venta.detalles.all()
    
    # Generar PDF
    generador = GeneradorPDF(venta, detalles)
    pdf_buffer = generador.generar_pdf()
    
    # Crear respuesta HTTP con el PDF
    response = HttpResponse(pdf_buffer, content_type='application/pdf')
    filename = f'{venta.get_tipo_documento_display()}_{venta.numero_documento}.pdf'
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    
    return response


@login_required
def enviar_pdf_email(request, venta_id):
    """Enviar PDF de compra por email"""
    venta = get_object_or_404(Venta, id=venta_id)
    
    # Verificar permisos
    if request.user.rol == 'cliente' and venta.cliente != request.user:
        messages.error(request, 'No tienes permiso.')
        return redirect('historial_compras')
    
    detalles = venta.detalles.all()
    
    # Generar PDF
    generador = GeneradorPDF(venta, detalles)
    pdf_buffer = generador.generar_pdf()
    
    # Preparar email
    subject = f'VetCare - {venta.get_tipo_documento_display()} N° {venta.numero_documento}'
    message = f'''
    Estimado/a {venta.cliente.get_full_name()},
    
    Adjunto encontrará su {venta.get_tipo_documento_display()} N° {venta.numero_documento}.
    
    Total: ${venta.total:,.0f}
    Fecha: {venta.fecha.strftime("%d/%m/%Y %H:%M")}
    
    Puede escanear el código QR en el documento para realizar el pago.
    
    Gracias por confiar en VetCare.
    Su mascota es nuestra prioridad.
    
    Saludos cordiales,
    Equipo VetCare
    '''
    
    email = EmailMessage(
        subject,
        message,
        settings.EMAIL_HOST_USER,
        [venta.cliente.email]
    )
    
    # Adjuntar PDF
    filename = f'{venta.get_tipo_documento_display()}_{venta.numero_documento}.pdf'
    email.attach(filename, pdf_buffer.read(), 'application/pdf')
    
    try:
        email.send()
        messages.success(request, f'PDF enviado exitosamente a {venta.cliente.email}.')
    except Exception as e:
        messages.error(request, f'Error al enviar el email: {str(e)}')
    
    return redirect('historial_compras')
