from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Count, Q, Sum, F
from django.db import models
from django.utils import timezone
from datetime import datetime, timedelta
from .forms import RegistroClienteForm, LoginForm
from .models import (
    Usuario, Mascota, ProductoInventario, Cita, 
    HistorialMedico, Vacuna, Venta, Servicio
)


# ==================== UTILIDADES ====================
def es_veterinario(user):
    return user.rol == 'veterinario'

def es_admin(user):
    return user.rol == 'admin'

def es_cliente(user):
    return user.rol == 'cliente'


# ==================== AUTENTICACIÓN ====================
def vista_registro(request):
    """Vista para el registro de nuevos clientes"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = RegistroClienteForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, f'¡Bienvenido {user.first_name}! Tu cuenta ha sido creada exitosamente.')
            return redirect('home')
        else:
            messages.error(request, 'Por favor, corrige los errores en el formulario.')
    else:
        form = RegistroClienteForm()
    
    return render(request, 'VetCareApp/registro.html', {'form': form})


def vista_login(request):
    """Vista para el inicio de sesión"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            recordarme = request.POST.get('recordarme')  # Nuevo campo
            
            user = authenticate(username=username, password=password)
            if user is not None:
                login(request, user)
                
                # Configurar duración de la sesión según "Recordarme"
                if recordarme:
                    # Recordar por 30 días
                    request.session.set_expiry(2592000)  # 30 días en segundos
                else:
                    # Cerrar sesión al cerrar navegador
                    request.session.set_expiry(0)
                
                messages.success(request, f'¡Bienvenido de nuevo, {user.first_name}!')
                return redirect('home')
        else:
            messages.error(request, 'Usuario o contraseña incorrectos.')
    else:
        form = LoginForm()
    
    return render(request, 'VetCareApp/login.html', {'form': form})


def vista_logout(request):
    """Vista para cerrar sesión"""
    logout(request)
    messages.info(request, 'Has cerrado sesión exitosamente.')
    return redirect('login')


def vista_index(request):
    """Vista de la página de inicio (landing page)"""
    if request.user.is_authenticated:
        return redirect('home')
    return render(request, 'VetCareApp/index.html')


# ==================== DASHBOARD PRINCIPAL ====================
@login_required
def vista_home(request):
    """Dashboard principal diferenciado por rol"""
    user = request.user
    
    if user.rol == 'cliente':
        return dashboard_cliente(request)
    elif user.rol == 'veterinario':
        return dashboard_veterinario(request)
    elif user.rol == 'admin':
        return dashboard_admin(request)
    else:
        return render(request, 'VetCareApp/home.html', {'user': user})


# ==================== DASHBOARDS POR ROL ====================
@login_required
def dashboard_cliente(request):
    """Dashboard para clientes"""
    mis_mascotas = Mascota.objects.filter(propietario=request.user, activo=True)
    proximas_citas = Cita.objects.filter(
        mascota__propietario=request.user,
        fecha_hora__gte=timezone.now(),
        estado__in=['pendiente', 'confirmada']
    ).order_by('fecha_hora')[:5]
    
    vacunas_proximas = Vacuna.objects.filter(
        mascota__propietario=request.user,
        fecha_proxima_dosis__gte=timezone.now(),
        fecha_proxima_dosis__lte=timezone.now() + timedelta(days=30)
    )
    
    context = {
        'user': request.user,
        'total_mascotas': mis_mascotas.count(),
        'proximas_citas': proximas_citas,
        'total_citas': proximas_citas.count(),
        'vacunas_pendientes': vacunas_proximas.count(),
        'mis_mascotas': mis_mascotas[:3],  # Últimas 3 mascotas
    }
    return render(request, 'VetCareApp/dashboard_cliente.html', context)


@login_required
@user_passes_test(lambda u: u.rol in ['veterinario', 'admin'])
def dashboard_veterinario(request):
    """Dashboard para veterinarios"""
    hoy = timezone.now().date()
    
    citas_hoy = Cita.objects.filter(
        fecha_hora__date=hoy,
        estado__in=['pendiente', 'confirmada']
    ).count()
    
    total_mascotas = Mascota.objects.filter(activo=True).count()
    
    productos_bajo_stock = ProductoInventario.objects.filter(
        stock__lte=models.F('stock_minimo'),
        activo=True
    ).count()
    
    citas_pendientes = Cita.objects.filter(
        estado='pendiente'
    ).order_by('fecha_hora')[:5]
    
    context = {
        'user': request.user,
        'citas_hoy': citas_hoy,
        'total_mascotas': total_mascotas,
        'productos_bajo_stock': productos_bajo_stock,
        'citas_pendientes': citas_pendientes,
    }
    return render(request, 'VetCareApp/dashboard_veterinario.html', context)


@login_required
@user_passes_test(es_admin)
def dashboard_admin(request):
    """Dashboard para administradores"""
    total_clientes = Usuario.objects.filter(rol='cliente', activo=True).count()
    total_veterinarios = Usuario.objects.filter(rol='veterinario', activo=True).count()
    total_mascotas = Mascota.objects.filter(activo=True).count()
    total_productos = ProductoInventario.objects.filter(activo=True).count()
    
    # Ventas del mes
    inicio_mes = timezone.now().replace(day=1, hour=0, minute=0, second=0)
    ventas_mes = Venta.objects.filter(fecha__gte=inicio_mes).aggregate(
        total=models.Sum('total')
    )['total'] or 0
    
    context = {
        'user': request.user,
        'total_clientes': total_clientes,
        'total_veterinarios': total_veterinarios,
        'total_mascotas': total_mascotas,
        'total_productos': total_productos,
        'ventas_mes': ventas_mes,
    }
    return render(request, 'VetCareApp/dashboard_admin.html', context)


# ==================== MASCOTAS ====================
@login_required
def lista_mascotas(request):
    """Lista de mascotas según el rol"""
    if request.user.rol == 'cliente':
        mascotas = Mascota.objects.filter(propietario=request.user, activo=True)
    else:
        mascotas = Mascota.objects.filter(activo=True)
    
    context = {'mascotas': mascotas}
    return render(request, 'VetCareApp/mascotas/lista.html', context)


@login_required
def detalle_mascota(request, mascota_id):
    """Detalle de una mascota"""
    mascota = get_object_or_404(Mascota, id=mascota_id, activo=True)
    
    # Verificar permisos
    if request.user.rol == 'cliente' and mascota.propietario != request.user:
        messages.error(request, 'No tienes permiso para ver esta mascota.')
        return redirect('lista_mascotas')
    
    historial = HistorialMedico.objects.filter(mascota=mascota).order_by('-fecha')[:5]
    vacunas = Vacuna.objects.filter(mascota=mascota).order_by('-fecha_aplicacion')[:5]
    citas = Cita.objects.filter(mascota=mascota).order_by('-fecha_hora')[:5]
    
    context = {
        'mascota': mascota,
        'historial': historial,
        'vacunas': vacunas,
        'citas': citas,
    }
    return render(request, 'VetCareApp/mascotas/detalle.html', context)


# ==================== PRODUCTOS ====================
@login_required
def lista_productos(request):
    """Lista de productos disponibles"""
    productos = ProductoInventario.objects.filter(activo=True, stock__gt=0)
    
    # Filtros
    categoria = request.GET.get('categoria')
    if categoria:
        productos = productos.filter(categoria=categoria)
    
    context = {
        'productos': productos,
        'categorias': ProductoInventario.CATEGORIAS,
    }
    return render(request, 'VetCareApp/productos/lista.html', context)


@login_required
@user_passes_test(lambda u: u.rol in ['veterinario', 'admin'])
@login_required
def gestionar_productos(request):
    """Gestión de productos para veterinario/admin"""
    if request.user.rol not in ['veterinario', 'admin']:
        messages.error(request, 'No tienes permiso para gestionar productos.')
        return redirect('home')
    
    productos = ProductoInventario.objects.all().order_by('-fecha_registro')
    context = {'productos': productos}
    return render(request, 'VetCareApp/productos/gestionar.html', context)


@login_required
def eliminar_producto(request, producto_id):
    """Desactivar/reactivar producto (no se elimina de la BD)"""
    if request.user.rol not in ['veterinario', 'admin']:
        messages.error(request, 'No tienes permiso para eliminar productos.')
        return redirect('home')
    
    producto = get_object_or_404(ProductoInventario, id=producto_id)
    
    if request.method == 'POST':
        # Cambiar el estado (toggle)
        producto.activo = not producto.activo
        producto.save()
        
        if producto.activo:
            messages.success(request, f'Producto "{producto.nombre}" reactivado exitosamente.')
        else:
            messages.success(request, f'Producto "{producto.nombre}" desactivado exitosamente. Ya no aparecerá en la tienda.')
        
        return redirect('gestionar_productos')
    
    return redirect('gestionar_productos')


# ==================== CITAS ====================
@login_required
def mis_citas(request):
    """Citas del usuario"""
    if request.user.rol == 'cliente':
        citas = Cita.objects.filter(mascota__propietario=request.user)
    else:
        citas = Cita.objects.filter(veterinario=request.user)
    
    citas = citas.order_by('-fecha_hora')
    context = {'citas': citas}
    return render(request, 'VetCareApp/citas/lista.html', context)


# ==================== PERFIL ====================
@login_required
def mi_perfil(request):
    """Perfil del usuario"""
    context = {'user': request.user}
    return render(request, 'VetCareApp/perfil/ver.html', context)


# ==================== MENSAJERÍA ====================
@login_required
def mensajes(request):
    """Sistema de mensajería simple"""
    veterinarios = Usuario.objects.filter(rol__in=['veterinario', 'admin'], activo=True)
    context = {'veterinarios': veterinarios}
    return render(request, 'VetCareApp/mensajes/lista.html', context)


# ==================== ADMIN - GESTIÓN DE USUARIOS ====================
@login_required
@user_passes_test(es_admin)
def gestionar_usuarios(request):
    """Gestión de usuarios (solo admin)"""
    usuarios = Usuario.objects.all().order_by('-fecha_registro')
    context = {'usuarios': usuarios}
    return render(request, 'VetCareApp/admin/usuarios.html', context)
