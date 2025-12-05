from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import (
    Usuario, Mascota, Servicio, Cita, HistorialMedico,
    Vacuna, ProductoInventario, Venta, DetalleVenta, Carrito, CarritoItem, Resena
)


@admin.register(Usuario)
class UsuarioAdmin(UserAdmin):
    """
    Administrador personalizado para el modelo Usuario
    """
    list_display = ('username', 'email', 'first_name', 'last_name', 'rol', 'rut', 'telefono', 'activo')
    list_filter = ('rol', 'activo', 'is_staff', 'fecha_registro')
    search_fields = ('username', 'email', 'first_name', 'last_name', 'rut')
    ordering = ('-fecha_registro',)
    
    fieldsets = UserAdmin.fieldsets + (
        ('Información Adicional', {
            'fields': ('rol', 'rut', 'telefono', 'direccion', 'fecha_nacimiento', 'foto_perfil', 'activo')
        }),
    )
    
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Información Adicional', {
            'fields': ('rol', 'rut', 'telefono', 'direccion', 'fecha_nacimiento', 'email', 'first_name', 'last_name')
        }),
    )


@admin.register(Mascota)
class MascotaAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Mascota
    """
    list_display = ('nombre', 'especie', 'raza', 'propietario', 'sexo', 'fecha_nacimiento', 'activo')
    list_filter = ('especie', 'sexo', 'esterilizado', 'activo', 'fecha_registro')
    search_fields = ('nombre', 'raza', 'propietario__first_name', 'propietario__last_name', 'microchip')
    ordering = ('-fecha_registro',)
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('propietario', 'nombre', 'especie', 'raza', 'sexo', 'fecha_nacimiento')
        }),
        ('Características Físicas', {
            'fields': ('color', 'peso', 'foto', 'esterilizado')
        }),
        ('Información Adicional', {
            'fields': ('microchip', 'alergias', 'observaciones', 'activo')
        }),
    )


@admin.register(Servicio)
class ServicioAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Servicio
    """
    list_display = ('nombre', 'categoria', 'precio', 'duracion_estimada', 'activo')
    list_filter = ('categoria', 'activo')
    search_fields = ('nombre', 'descripcion')
    ordering = ('categoria', 'nombre')


@admin.register(Cita)
class CitaAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Cita
    """
    list_display = ('id', 'mascota', 'veterinario', 'servicio', 'fecha_hora', 'estado')
    list_filter = ('estado', 'fecha_hora', 'servicio')
    search_fields = ('mascota__nombre', 'veterinario__first_name', 'veterinario__last_name', 'motivo')
    ordering = ('-fecha_hora',)
    date_hierarchy = 'fecha_hora'
    
    fieldsets = (
        ('Información de la Cita', {
            'fields': ('mascota', 'veterinario', 'servicio', 'fecha_hora', 'estado')
        }),
        ('Detalles', {
            'fields': ('motivo', 'observaciones')
        }),
    )


@admin.register(HistorialMedico)
class HistorialMedicoAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo HistorialMedico
    """
    list_display = ('mascota', 'veterinario', 'fecha', 'diagnostico_corto', 'peso')
    list_filter = ('fecha', 'veterinario')
    search_fields = ('mascota__nombre', 'diagnostico', 'sintomas', 'tratamiento')
    ordering = ('-fecha',)
    date_hierarchy = 'fecha'
    
    fieldsets = (
        ('Información General', {
            'fields': ('mascota', 'cita', 'veterinario', 'fecha')
        }),
        ('Diagnóstico', {
            'fields': ('sintomas', 'diagnostico', 'tratamiento', 'medicamentos')
        }),
        ('Datos Clínicos', {
            'fields': ('peso', 'temperatura', 'examenes_realizados')
        }),
        ('Seguimiento', {
            'fields': ('proxima_visita', 'archivos_adjuntos', 'observaciones')
        }),
    )
    
    def diagnostico_corto(self, obj):
        return obj.diagnostico[:50] + '...' if len(obj.diagnostico) > 50 else obj.diagnostico
    diagnostico_corto.short_description = 'Diagnóstico'


@admin.register(Vacuna)
class VacunaAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Vacuna
    """
    list_display = ('mascota', 'nombre_vacuna', 'fecha_aplicacion', 'fecha_proxima_dosis', 'veterinario')
    list_filter = ('fecha_aplicacion', 'fecha_proxima_dosis', 'veterinario')
    search_fields = ('mascota__nombre', 'nombre_vacuna', 'laboratorio', 'lote')
    ordering = ('-fecha_aplicacion',)
    date_hierarchy = 'fecha_aplicacion'


@admin.register(ProductoInventario)
class ProductoInventarioAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo ProductoInventario
    """
    list_display = ('codigo', 'nombre', 'categoria', 'marca', 'precio_venta', 'stock', 'necesita_reposicion', 'activo')
    list_filter = ('categoria', 'activo', 'fecha_registro')
    search_fields = ('codigo', 'nombre', 'descripcion', 'marca', 'proveedor')
    ordering = ('nombre',)
    
    fieldsets = (
        ('Información Básica', {
            'fields': ('codigo', 'nombre', 'descripcion', 'categoria', 'marca')
        }),
        ('Precios', {
            'fields': ('precio_compra', 'precio_venta')
        }),
        ('Inventario', {
            'fields': ('stock', 'stock_minimo', 'fecha_vencimiento')
        }),
        ('Otros Datos', {
            'fields': ('proveedor', 'foto', 'activo')
        }),
    )
    
    def necesita_reposicion(self, obj):
        return obj.necesita_reposicion
    necesita_reposicion.boolean = True
    necesita_reposicion.short_description = 'Necesita Reposición'


class DetalleVentaInline(admin.TabularInline):
    """
    Inline para mostrar detalles de venta dentro de Venta
    """
    model = DetalleVenta
    extra = 1
    fields = ('producto', 'servicio', 'descripcion', 'cantidad', 'precio_unitario', 'subtotal')
    readonly_fields = ('subtotal',)


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Venta
    """
    list_display = ('numero_documento', 'tipo_documento', 'cliente', 'fecha', 'total', 'metodo_pago')
    list_filter = ('tipo_documento', 'metodo_pago', 'fecha')
    search_fields = ('numero_documento', 'cliente__first_name', 'cliente__last_name')
    ordering = ('-fecha',)
    date_hierarchy = 'fecha'
    inlines = [DetalleVentaInline]
    
    fieldsets = (
        ('Información del Documento', {
            'fields': ('numero_documento', 'tipo_documento', 'cliente', 'vendedor')
        }),
        ('Montos', {
            'fields': ('subtotal', 'descuento', 'iva', 'total')
        }),
        ('Pago', {
            'fields': ('metodo_pago', 'observaciones')
        }),
    )


@admin.register(DetalleVenta)
class DetalleVentaAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo DetalleVenta
    """
    list_display = ('venta', 'descripcion', 'cantidad', 'precio_unitario', 'subtotal')
    list_filter = ('venta__fecha',)
    search_fields = ('descripcion', 'venta__numero_documento')
    ordering = ('-venta__fecha',)


# ==================== CARRITO DE COMPRAS ====================

class CarritoItemInline(admin.TabularInline):
    """
    Inline para mostrar items del carrito
    """
    model = CarritoItem
    extra = 0
    readonly_fields = ('get_subtotal', 'fecha_agregado')
    fields = ('producto', 'cantidad', 'get_subtotal', 'fecha_agregado')
    
    def get_subtotal(self, obj):
        return f"${obj.get_subtotal():,.0f}"
    get_subtotal.short_description = 'Subtotal'


@admin.register(Carrito)
class CarritoAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Carrito
    """
    list_display = ('usuario', 'get_cantidad_items', 'get_total', 'fecha_actualizacion')
    search_fields = ('usuario__username', 'usuario__email', 'usuario__rut')
    readonly_fields = ('fecha_creacion', 'fecha_actualizacion', 'get_total', 'get_cantidad_items')
    inlines = [CarritoItemInline]
    
    def get_total(self, obj):
        return f"${obj.get_total():,.0f}"
    get_total.short_description = 'Total'


@admin.register(CarritoItem)
class CarritoItemAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo CarritoItem
    """
    list_display = ('carrito', 'producto', 'cantidad', 'get_subtotal', 'fecha_agregado')
    list_filter = ('fecha_agregado',)
    search_fields = ('carrito__usuario__username', 'producto__nombre')
    readonly_fields = ('get_subtotal', 'fecha_agregado')
    
    def get_subtotal(self, obj):
        return f"${obj.get_subtotal():,.0f}"
    get_subtotal.short_description = 'Subtotal'


@admin.register(Resena)
class ResenaAdmin(admin.ModelAdmin):
    """
    Administrador para el modelo Resena
    """
    list_display = ('usuario', 'veterinario', 'calificacion', 'fecha_creacion', 'moderada')
    list_filter = ('calificacion', 'moderada', 'fecha_creacion')
    search_fields = ('usuario__username', 'veterinario__first_name', 'veterinario__last_name', 'comentario')
    ordering = ('-fecha_creacion',)
    date_hierarchy = 'fecha_creacion'
    list_editable = ('moderada',)
    
    fieldsets = (
        ('Información de la Reseña', {
            'fields': ('cita', 'usuario', 'veterinario', 'calificacion')
        }),
        ('Contenido', {
            'fields': ('comentario', 'moderada')
        }),
    )
    readonly_fields = ('fecha_creacion',)
