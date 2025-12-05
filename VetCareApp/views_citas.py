"""
Vistas para la gestión de citas (HU6: Reprogramar/Cancelar)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.core.mail import send_mail
from django.conf import settings
from datetime import timedelta
from .models import Cita, Usuario


@login_required
def reprogramar_cita(request, cita_id):
    """
    HU6: Reprogramar cita (solo si es al menos 6 horas antes)
    """
    cita = get_object_or_404(Cita, id=cita_id)
    
    # Verificar permisos: solo el propietario de la mascota o el admin pueden reprogramar
    if request.user.rol == 'cliente':
        if cita.mascota.propietario != request.user:
            messages.error(request, 'No tienes permiso para reprogramar esta cita.')
            return redirect('mis_citas')
    elif request.user.rol not in ['admin', 'veterinario']:
        messages.error(request, 'No tienes permiso para reprogramar citas.')
        return redirect('mis_citas')
    
    # Verificar si puede reprogramar
    if not cita.puede_reprogramar():
        tiempo_limite = cita.fecha_hora - timedelta(hours=6)
        if timezone.now() >= tiempo_limite:
            messages.error(request, 'No se puede reprogramar la cita. Debe hacerse al menos 6 horas antes.')
        else:
            messages.error(request, 'Esta cita no puede ser reprogramada (estado: {}).'.format(cita.get_estado_display()))
        return redirect('mis_citas')
    
    if request.method == 'POST':
        nueva_fecha = request.POST.get('nueva_fecha')
        nueva_hora = request.POST.get('nueva_hora')
        motivo_reprogramacion = request.POST.get('motivo_reprogramacion', '')
        
        if not nueva_fecha or not nueva_hora:
            messages.error(request, 'Debe seleccionar fecha y hora para la nueva cita.')
            return render(request, 'VetCareApp/citas/reprogramar.html', {'cita': cita})
        
        try:
            # Combinar fecha y hora
            nueva_fecha_hora_str = f"{nueva_fecha} {nueva_hora}"
            nueva_fecha_hora = timezone.make_aware(
                timezone.datetime.strptime(nueva_fecha_hora_str, '%Y-%m-%d %H:%M')
            )
            
            # Validar que la nueva fecha sea futura y al menos 6 horas desde ahora
            if nueva_fecha_hora < timezone.now() + timedelta(hours=6):
                messages.error(request, 'La nueva fecha debe ser al menos 6 horas en el futuro.')
                return render(request, 'VetCareApp/citas/reprogramar.html', {'cita': cita})
            
            # Crear nueva cita (mantiene la relación)
            cita_antigua_fecha = cita.fecha_hora
            cita.fecha_hora = nueva_fecha_hora
            cita.estado = 'pendiente'  # Vuelve a pendiente
            cita.observaciones = f"{cita.observaciones or ''}\n\nReprogramada desde {cita_antigua_fecha.strftime('%d/%m/%Y %H:%M')}. Motivo: {motivo_reprogramacion}"
            cita.save()
            
            # Enviar email al veterinario
            try:
                send_mail(
                    subject=f'Cita Reprogramada - {cita.mascota.nombre}',
                    message=f"""
Estimado/a Dr./Dra. {cita.veterinario.get_full_name()},

La cita ha sido reprogramada:

Mascota: {cita.mascota.nombre}
Propietario: {cita.mascota.propietario.get_full_name()}
Nueva Fecha: {nueva_fecha_hora.strftime('%d/%m/%Y')}
Nueva Hora: {nueva_fecha_hora.strftime('%H:%M')}
Motivo: {motivo_reprogramacion or 'No especificado'}

Saludos,
Sistema VetCare
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[cita.veterinario.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error enviando email: {e}")
            
            messages.success(request, '¡Cita reprogramada exitosamente!')
            return redirect('mis_citas')
            
        except ValueError:
            messages.error(request, 'Formato de fecha u hora inválido.')
            return render(request, 'VetCareApp/citas/reprogramar.html', {'cita': cita})
    
    # GET: Mostrar formulario
    # Calcular fecha mínima (6 horas desde ahora)
    fecha_minima = timezone.now() + timedelta(hours=6)
    
    context = {
        'cita': cita,
        'fecha_minima': fecha_minima.strftime('%Y-%m-%dT%H:%M'),
        'fecha_sugerida': (cita.fecha_hora + timedelta(days=1)).strftime('%Y-%m-%d'),
        'hora_sugerida': cita.fecha_hora.strftime('%H:%M'),
    }
    return render(request, 'VetCareApp/citas/reprogramar.html', context)


@login_required
def cancelar_cita(request, cita_id):
    """
    HU6: Cancelar cita (solo si es al menos 6 horas antes)
    """
    cita = get_object_or_404(Cita, id=cita_id)
    
    # Verificar permisos
    if request.user.rol == 'cliente':
        if cita.mascota.propietario != request.user:
            messages.error(request, 'No tienes permiso para cancelar esta cita.')
            return redirect('mis_citas')
    elif request.user.rol not in ['admin', 'veterinario']:
        messages.error(request, 'No tienes permiso para cancelar citas.')
        return redirect('mis_citas')
    
    # Verificar si puede cancelar
    if not cita.puede_cancelar():
        tiempo_limite = cita.fecha_hora - timedelta(hours=6)
        if timezone.now() >= tiempo_limite:
            messages.error(request, 'No se puede cancelar la cita. Debe hacerse al menos 6 horas antes.')
        else:
            messages.error(request, 'Esta cita no puede ser cancelada (estado: {}).'.format(cita.get_estado_display()))
        return redirect('mis_citas')
    
    if request.method == 'POST':
        razon = request.POST.get('razon_cancelacion', '')
        confirmar = request.POST.get('confirmar')
        
        if confirmar == 'SI':
            # Cancelar la cita
            cita.estado = 'cancelada'
            cita.razon_cancelacion = razon
            cita.cancelada_por = request.user
            cita.fecha_cancelacion = timezone.now()
            cita.save()
            
            # Enviar email al veterinario
            try:
                send_mail(
                    subject=f'Cita Cancelada - {cita.mascota.nombre}',
                    message=f"""
Estimado/a Dr./Dra. {cita.veterinario.get_full_name()},

La cita ha sido cancelada:

Mascota: {cita.mascota.nombre}
Propietario: {cita.mascota.propietario.get_full_name()}
Fecha: {cita.fecha_hora.strftime('%d/%m/%Y %H:%M')}
Cancelada por: {request.user.get_full_name()}
Razón: {razon or 'No especificada'}

El horario queda disponible para otros clientes.

Saludos,
Sistema VetCare
                    """,
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[cita.veterinario.email],
                    fail_silently=True,
                )
            except Exception as e:
                print(f"Error enviando email: {e}")
            
            messages.success(request, '¡Cita cancelada exitosamente! El horario ha sido liberado.')
            return redirect('mis_citas')
        else:
            messages.warning(request, 'Cancelación no confirmada.')
            return redirect('mis_citas')
    
    # GET: Mostrar formulario de confirmación
    context = {'cita': cita}
    return render(request, 'VetCareApp/citas/cancelar.html', context)


@login_required
def detalle_cita(request, cita_id):
    """
    Vista de detalle de una cita
    """
    cita = get_object_or_404(Cita, id=cita_id)
    
    # Verificar permisos
    if request.user.rol == 'cliente':
        if cita.mascota.propietario != request.user:
            messages.error(request, 'No tienes permiso para ver esta cita.')
            return redirect('mis_citas')
    elif request.user.rol == 'veterinario':
        if cita.veterinario != request.user:
            messages.error(request, 'No tienes permiso para ver esta cita.')
            return redirect('mis_citas')
    # Admin puede ver todo
    
    context = {
        'cita': cita,
        'puede_reprogramar': cita.puede_reprogramar(),
        'puede_cancelar': cita.puede_cancelar(),
        'puede_dejar_resena': cita.puede_dejar_resena(),
    }
    return render(request, 'VetCareApp/citas/detalle.html', context)
