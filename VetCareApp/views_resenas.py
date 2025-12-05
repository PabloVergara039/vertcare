"""
Vistas para el sistema de reseñas (HU12)
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.db.models import Avg, Count
from .models import Resena, Cita, Usuario


@login_required
def crear_resena(request, cita_id):
    """
    HU12: Dejar reseña del servicio (solo después de cita completada)
    """
    cita = get_object_or_404(Cita, id=cita_id)
    
    # Verificar permisos: solo el propietario de la mascota
    if cita.mascota.propietario != request.user:
        messages.error(request, 'No tienes permiso para reseñar esta cita.')
        return redirect('mis_citas')
    
    # Verificar que la cita esté completada
    if not cita.puede_dejar_resena():
        messages.error(request, 'Solo puedes dejar reseña después de que la cita esté completada.')
        return redirect('mis_citas')
    
    # Verificar que no exista ya una reseña
    if hasattr(cita, 'resena'):
        messages.warning(request, 'Ya has dejado una reseña para esta cita.')
        return redirect('mis_citas')
    
    if request.method == 'POST':
        calificacion = request.POST.get('calificacion')
        comentario = request.POST.get('comentario', '').strip()
        
        # Validaciones
        if not calificacion:
            messages.error(request, 'Debes seleccionar una calificación.')
            return render(request, 'VetCareApp/resenas/crear.html', {'cita': cita})
        
        try:
            calificacion = int(calificacion)
            if calificacion < 1 or calificacion > 5:
                raise ValueError
        except ValueError:
            messages.error(request, 'Calificación inválida.')
            return render(request, 'VetCareApp/resenas/crear.html', {'cita': cita})
        
        if not comentario:
            messages.error(request, 'Debes escribir un comentario.')
            return render(request, 'VetCareApp/resenas/crear.html', {'cita': cita})
        
        if len(comentario) < 10:
            messages.error(request, 'El comentario debe tener al menos 10 caracteres.')
            return render(request, 'VetCareApp/resenas/crear.html', {'cita': cita})
        
        # Crear reseña
        resena = Resena.objects.create(
            cita=cita,
            usuario=request.user,
            veterinario=cita.veterinario,
            calificacion=calificacion,
            comentario=comentario,
            moderada=True  # Por defecto visible, admin puede ocultar después
        )
        
        messages.success(request, '¡Gracias por tu reseña! Ha sido publicada exitosamente.')
        return redirect('ver_resenas', veterinario_id=cita.veterinario.id)
    
    # GET: Mostrar formulario
    context = {'cita': cita}
    return render(request, 'VetCareApp/resenas/crear.html', context)


def ver_resenas(request, veterinario_id):
    """
    HU12: Ver reseñas públicas de un veterinario
    """
    veterinario = get_object_or_404(Usuario, id=veterinario_id, rol='veterinario')
    
    # Obtener reseñas moderadas (visibles)
    resenas = Resena.objects.filter(
        veterinario=veterinario,
        moderada=True
    ).select_related('usuario', 'cita')
    
    # Calcular estadísticas
    stats = resenas.aggregate(
        promedio=Avg('calificacion'),
        total=Count('id')
    )
    
    # Contar por calificación
    calificaciones = {
        5: resenas.filter(calificacion=5).count(),
        4: resenas.filter(calificacion=4).count(),
        3: resenas.filter(calificacion=3).count(),
        2: resenas.filter(calificacion=2).count(),
        1: resenas.filter(calificacion=1).count(),
    }
    
    context = {
        'veterinario': veterinario,
        'resenas': resenas,
        'promedio': round(stats['promedio'], 1) if stats['promedio'] else 0,
        'total_resenas': stats['total'],
        'calificaciones': calificaciones,
    }
    return render(request, 'VetCareApp/resenas/ver.html', context)


def lista_veterinarios_resenas(request):
    """
    Lista de veterinarios con sus calificaciones promedio
    """
    veterinarios = Usuario.objects.filter(rol='veterinario', activo=True)
    
    # Agregar estadísticas de reseñas a cada veterinario
    veterinarios_con_stats = []
    for vet in veterinarios:
        resenas = Resena.objects.filter(veterinario=vet, moderada=True)
        stats = resenas.aggregate(
            promedio=Avg('calificacion'),
            total=Count('id')
        )
        veterinarios_con_stats.append({
            'veterinario': vet,
            'promedio': round(stats['promedio'], 1) if stats['promedio'] else 0,
            'total_resenas': stats['total'],
        })
    
    # Ordenar por promedio descendente
    veterinarios_con_stats.sort(key=lambda x: x['promedio'], reverse=True)
    
    context = {'veterinarios_con_stats': veterinarios_con_stats}
    return render(request, 'VetCareApp/resenas/lista_veterinarios.html', context)


@login_required
def mis_resenas(request):
    """
    Reseñas que el usuario ha dejado
    """
    resenas = Resena.objects.filter(usuario=request.user).select_related('cita', 'veterinario')
    context = {'resenas': resenas}
    return render(request, 'VetCareApp/resenas/mis_resenas.html', context)


@login_required
def editar_resena(request, resena_id):
    """
    Editar una reseña existente (solo el autor)
    """
    resena = get_object_or_404(Resena, id=resena_id)
    
    # Verificar permisos
    if resena.usuario != request.user:
        messages.error(request, 'No tienes permiso para editar esta reseña.')
        return redirect('mis_resenas')
    
    if request.method == 'POST':
        calificacion = request.POST.get('calificacion')
        comentario = request.POST.get('comentario', '').strip()
        
        # Validaciones
        if not calificacion or not comentario:
            messages.error(request, 'Debes completar todos los campos.')
            return render(request, 'VetCareApp/resenas/editar.html', {'resena': resena})
        
        try:
            calificacion = int(calificacion)
            if calificacion < 1 or calificacion > 5:
                raise ValueError
        except ValueError:
            messages.error(request, 'Calificación inválida.')
            return render(request, 'VetCareApp/resenas/editar.html', {'resena': resena})
        
        if len(comentario) < 10:
            messages.error(request, 'El comentario debe tener al menos 10 caracteres.')
            return render(request, 'VetCareApp/resenas/editar.html', {'resena': resena})
        
        # Actualizar
        resena.calificacion = calificacion
        resena.comentario = comentario
        resena.save()
        
        messages.success(request, '¡Reseña actualizada exitosamente!')
        return redirect('mis_resenas')
    
    # GET: Mostrar formulario con datos actuales
    context = {'resena': resena}
    return render(request, 'VetCareApp/resenas/editar.html', context)


@login_required
def eliminar_resena(request, resena_id):
    """
    Eliminar una reseña (solo el autor o admin)
    """
    resena = get_object_or_404(Resena, id=resena_id)
    
    # Verificar permisos
    if resena.usuario != request.user and request.user.rol != 'admin':
        messages.error(request, 'No tienes permiso para eliminar esta reseña.')
        return redirect('mis_resenas')
    
    if request.method == 'POST':
        confirmar = request.POST.get('confirmar')
        if confirmar == 'SI':
            resena.delete()
            messages.success(request, 'Reseña eliminada exitosamente.')
            return redirect('mis_resenas')
    
    context = {'resena': resena}
    return render(request, 'VetCareApp/resenas/eliminar.html', context)
