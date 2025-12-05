"""
VISTAS ADICIONALES FUNCIONALES PARA VETCARE
Todas las funcionalidades que faltaban
"""
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.db.models import Sum, Count
from .models import (
    Usuario, Mascota, ProductoInventario, Cita, 
    HistorialMedico, Venta, DetalleVenta, Servicio
)
from .forms import MascotaForm, MascotaClienteForm


# ==================== TIENDA (CLIENTE) ====================
@login_required
def tienda(request):
    """Vista de tienda para que clientes compren productos"""
    productos = ProductoInventario.objects.filter(activo=True, stock__gt=0).order_by('-fecha_registro')
    
    # Filtros
    categoria = request.GET.get('categoria')
    buscar = request.GET.get('buscar')
    
    if categoria:
        productos = productos.filter(categoria=categoria)
    if buscar:
        productos = productos.filter(nombre__icontains=buscar)
    
    context = {
        'productos': productos,
        'categorias': ProductoInventario.CATEGORIAS,
    }
    return render(request, 'VetCareApp/tienda/index.html', context)


@login_required
def detalle_producto(request, producto_id):
    """Detalle de un producto"""
    producto = get_object_or_404(ProductoInventario, id=producto_id, activo=True)
    
    # Obtener productos relacionados (misma categoría, excluyendo el actual)
    productos_relacionados = ProductoInventario.objects.filter(
        categoria=producto.categoria,
        activo=True,
        stock__gt=0
    ).exclude(id=producto_id)[:4]  # Máximo 4 productos relacionados
    
    context = {
        'producto': producto,
        'productos_relacionados': productos_relacionados
    }
    return render(request, 'VetCareApp/tienda/detalle.html', context)


# ==================== GESTIÓN DE PRODUCTOS (VET/ADMIN) ====================
@login_required
def registrar_mi_mascota(request):
    """Cliente registra su propia mascota"""
    if request.user.rol != 'cliente':
        messages.error(request, 'Solo clientes pueden registrar sus mascotas aquí.')
        return redirect('home')
    
    if request.method == 'POST':
        form = MascotaClienteForm(request.POST, request.FILES)
        if form.is_valid():
            mascota = form.save(commit=False)
            mascota.propietario = request.user  # Asignar automáticamente al cliente
            mascota.save()
            messages.success(request, f'¡Mascota {mascota.nombre} registrada exitosamente!')
            return redirect('lista_mascotas')
        else:
            messages.error(request, 'Por favor corrige los errores del formulario.')
    else:
        form = MascotaClienteForm()
    
    return render(request, 'VetCareApp/mascotas/registrar.html', {'form': form})


# ==================== GESTIÓN DE PRODUCTOS (VET/ADMIN) ====================
@login_required
@login_required
def agregar_producto(request):
    """Agregar nuevo producto al inventario"""
    if request.user.rol not in ['veterinario', 'admin']:
        messages.error(request, 'No tienes permiso para agregar productos.')
        return redirect('home')
    
    if request.method == 'POST':
        try:
            producto = ProductoInventario.objects.create(
                codigo=request.POST.get('codigo'),
                nombre=request.POST.get('nombre'),
                descripcion=request.POST.get('descripcion'),
                categoria=request.POST.get('categoria'),
                marca=request.POST.get('marca', ''),
                precio_compra=request.POST.get('precio_compra'),
                precio_venta=request.POST.get('precio_venta'),
                stock=request.POST.get('stock', 0),
                stock_minimo=request.POST.get('stock_minimo', 5),
                proveedor=request.POST.get('proveedor', ''),
            )
            
            if request.FILES.get('foto'):
                producto.foto = request.FILES['foto']
                producto.save()
            
            messages.success(request, f'Producto {producto.nombre} agregado exitosamente.')
            return redirect('gestionar_productos')
        except Exception as e:
            messages.error(request, f'Error al agregar producto: {str(e)}')
    
    return render(request, 'VetCareApp/productos/agregar.html', {
        'categorias': ProductoInventario.CATEGORIAS
    })


@login_required
def editar_producto(request, producto_id):
    """Editar producto existente"""
    if request.user.rol not in ['veterinario', 'admin']:
        messages.error(request, 'No tienes permiso.')
        return redirect('home')
    
    producto = get_object_or_404(ProductoInventario, id=producto_id)
    
    if request.method == 'POST':
        try:
            producto.nombre = request.POST.get('nombre')
            producto.descripcion = request.POST.get('descripcion')
            producto.categoria = request.POST.get('categoria')
            producto.marca = request.POST.get('marca', '')
            producto.precio_compra = request.POST.get('precio_compra')
            producto.precio_venta = request.POST.get('precio_venta')
            producto.stock = request.POST.get('stock')
            producto.stock_minimo = request.POST.get('stock_minimo', 5)
            producto.proveedor = request.POST.get('proveedor', '')
            
            if request.FILES.get('foto'):
                producto.foto = request.FILES['foto']
            
            producto.save()
            messages.success(request, f'Producto {producto.nombre} actualizado.')
            return redirect('gestionar_productos')
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    return render(request, 'VetCareApp/productos/editar.html', {
        'producto': producto,
        'categorias': ProductoInventario.CATEGORIAS
    })


# ==================== GESTIÓN DE USUARIOS (ADMIN) ====================
@login_required
def crear_veterinario(request):
    """Admin crea nuevos veterinarios"""
    if request.user.rol != 'admin':
        messages.error(request, 'Solo administradores pueden crear veterinarios.')
        return redirect('home')
    
    if request.method == 'POST':
        try:
            username = request.POST.get('username')
            email = request.POST.get('email')
            password = request.POST.get('password')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            rut = request.POST.get('rut')
            telefono = request.POST.get('telefono', '')
            
            # Verificar si ya existe
            if Usuario.objects.filter(username=username).exists():
                messages.error(request, 'El nombre de usuario ya existe.')
                return redirect('crear_veterinario')
            
            # Crear veterinario
            veterinario = Usuario.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name,
                rut=rut,
                telefono=telefono,
                rol='veterinario'
            )
            
            messages.success(request, f'Veterinario {veterinario.get_full_name()} creado exitosamente.')
            return redirect('gestionar_usuarios')
        except Exception as e:
            messages.error(request, f'Error al crear veterinario: {str(e)}')
    
    return render(request, 'VetCareApp/admin/crear_veterinario.html')


# ==================== VENTAS (ADMIN) ====================
@login_required
def lista_ventas(request):
    """Ver todas las ventas (Admin)"""
    if request.user.rol != 'admin':
        messages.error(request, 'Solo administradores pueden ver ventas.')
        return redirect('home')
    
    ventas = Venta.objects.all().order_by('-fecha')
    
    # Estadísticas
    total_ventas = ventas.aggregate(total=Sum('total'))['total'] or 0
    total_boletas = ventas.filter(tipo_documento='boleta').count()
    total_facturas = ventas.filter(tipo_documento='factura').count()
    
    context = {
        'ventas': ventas,
        'total_ventas': total_ventas,
        'total_boletas': total_boletas,
        'total_facturas': total_facturas,
    }
    return render(request, 'VetCareApp/admin/ventas.html', context)


# ==================== HISTORIAL MÉDICO (VETERINARIO) ====================
@login_required
def crear_historial(request):
    """Veterinario crea historial médico"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Solo veterinarios pueden crear historiales.')
        return redirect('home')
    
    if request.method == 'POST':
        try:
            mascota_id = request.POST.get('mascota')
            mascota = get_object_or_404(Mascota, id=mascota_id)
            
            historial = HistorialMedico.objects.create(
                mascota=mascota,
                veterinario=request.user,
                diagnostico=request.POST.get('diagnostico'),
                sintomas=request.POST.get('sintomas'),
                tratamiento=request.POST.get('tratamiento'),
                medicamentos=request.POST.get('medicamentos', ''),
                examenes_realizados=request.POST.get('examenes_realizados', ''),
                peso=request.POST.get('peso'),
                temperatura=request.POST.get('temperatura', ''),
                observaciones=request.POST.get('observaciones', ''),
            )
            
            if request.FILES.get('archivos_adjuntos'):
                historial.archivos_adjuntos = request.FILES['archivos_adjuntos']
                historial.save()
            
            messages.success(request, 'Historial médico creado exitosamente.')
            return redirect('detalle_mascota', mascota_id=mascota.id)
        except Exception as e:
            messages.error(request, f'Error: {str(e)}')
    
    mascotas = Mascota.objects.filter(activo=True)
    return render(request, 'VetCareApp/veterinario/crear_historial.html', {
        'mascotas': mascotas
    })


@login_required
def lista_historiales(request):
    """Ver todos los historiales médicos"""
    if request.user.rol != 'veterinario':
        messages.error(request, 'Solo veterinarios pueden ver historiales.')
        return redirect('home')
    
    historiales = HistorialMedico.objects.filter(
        veterinario=request.user
    ).order_by('-fecha')
    
    context = {'historiales': historiales}
    return render(request, 'VetCareApp/veterinario/historiales.html', context)


# ==================== CONFIGURACIÓN (TODOS) ====================
@login_required
def configuracion(request):
    """Página de configuración del usuario"""
    if request.method == 'POST':
        # Aquí puedes agregar preferencias de usuario
        # Por ahora solo un placeholder
        messages.success(request, 'Configuración guardada.')
        return redirect('configuracion')
    
    return render(request, 'VetCareApp/configuracion/index.html')
