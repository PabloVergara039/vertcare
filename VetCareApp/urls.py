from django.urls import path
from . import views
from .views_auth import olvidar_contrasena, verificar_codigo, nueva_contrasena
from .views_carrito import (
    agregar_al_carrito, ver_carrito, actualizar_cantidad_carrito,
    eliminar_del_carrito, vaciar_carrito, procesar_compra, historial_compras
)
from .views_extras import (
    # Adopción
    lista_adopciones, detalle_adopcion, solicitar_adopcion,
    mis_solicitudes_adopcion, gestionar_adopciones, agregar_mascota_adopcion,
    editar_mascota_adopcion, revisar_solicitud_adopcion,
    # Chat
    lista_chats, ver_chat, iniciar_chat,
    # Mascotas (veterinarios)
    agregar_mascota, editar_mascota,
    # Citas
    agendar_cita,
    # Perfil
    editar_perfil,
    # Compras (PDFs)
    generar_pdf_compra, enviar_pdf_email,
)
from .views_admin import (
    # Tienda
    tienda, detalle_producto,
    # Productos
    agregar_producto, editar_producto,
    # Admin
    crear_veterinario, lista_ventas,
    # Historiales
    crear_historial, lista_historiales,
    # Configuración
    configuracion,
    # Mascotas cliente
    registrar_mi_mascota,
)
from .views_citas import (
    reprogramar_cita, cancelar_cita, detalle_cita,
)
from .views_resenas import (
    crear_resena, ver_resenas, lista_veterinarios_resenas,
    mis_resenas, editar_resena, eliminar_resena,
)

urlpatterns = [
    # ==================== PÁGINAS PRINCIPALES ====================
    path('', views.vista_index, name='index'),
    path('home/', views.vista_home, name='home'),
    
    # ==================== AUTENTICACIÓN ====================
    path('registro/', views.vista_registro, name='registro'),
    path('login/', views.vista_login, name='login'),
    path('logout/', views.vista_logout, name='logout'),
    path('olvidar-contrasena/', olvidar_contrasena, name='olvidar_contrasena'),
    path('verificar-codigo/', verificar_codigo, name='verificar_codigo'),
    path('nueva-contrasena/', nueva_contrasena, name='nueva_contrasena'),
    
    # ==================== TIENDA (CLIENTE) ====================
    path('tienda/', tienda, name='tienda'),
    path('tienda/producto/<int:producto_id>/', detalle_producto, name='detalle_producto'),
    
    # ==================== ADOPCIÓN ====================
    path('adopcion/', lista_adopciones, name='lista_adopciones'),
    path('adopcion/<int:mascota_id>/', detalle_adopcion, name='detalle_adopcion'),
    path('adopcion/<int:mascota_id>/solicitar/', solicitar_adopcion, name='solicitar_adopcion'),
    path('adopcion/mis-solicitudes/', mis_solicitudes_adopcion, name='mis_solicitudes_adopcion'),
    path('adopcion/gestionar/', gestionar_adopciones, name='gestionar_adopciones'),
    path('adopcion/agregar/', agregar_mascota_adopcion, name='agregar_mascota_adopcion'),
    path('adopcion/editar/<int:mascota_id>/', editar_mascota_adopcion, name='editar_mascota_adopcion'),
    path('adopcion/revisar/<int:solicitud_id>/', revisar_solicitud_adopcion, name='revisar_solicitud_adopcion'),
    
    # ==================== MASCOTAS ====================
    path('mascotas/', views.lista_mascotas, name='lista_mascotas'),
    path('mascotas/<int:mascota_id>/', views.detalle_mascota, name='detalle_mascota'),
    path('mascotas/registrar/', registrar_mi_mascota, name='registrar_mi_mascota'),  # Cliente registra la suya
    path('mascotas/agregar/', agregar_mascota, name='agregar_mascota'),  # Veterinario agrega
    path('mascotas/editar/<int:mascota_id>/', editar_mascota, name='editar_mascota'),
    
    # ==================== PRODUCTOS ====================
    path('productos/', views.lista_productos, name='lista_productos'),
    path('productos/gestionar/', views.gestionar_productos, name='gestionar_productos'),
    path('productos/agregar/', agregar_producto, name='agregar_producto'),
    path('productos/editar/<int:producto_id>/', editar_producto, name='editar_producto'),
    path('productos/eliminar/<int:producto_id>/', views.eliminar_producto, name='eliminar_producto'),
    
    # ==================== CITAS ====================
    path('citas/', views.mis_citas, name='mis_citas'),
    path('citas/agendar/', agendar_cita, name='agendar_cita'),
    path('citas/<int:cita_id>/', detalle_cita, name='detalle_cita'),
    path('citas/<int:cita_id>/reprogramar/', reprogramar_cita, name='reprogramar_cita'),
    path('citas/<int:cita_id>/cancelar/', cancelar_cita, name='cancelar_cita'),
    
    # ==================== RESEÑAS ====================
    path('resenas/crear/<int:cita_id>/', crear_resena, name='crear_resena'),
    path('resenas/veterinario/<int:veterinario_id>/', ver_resenas, name='ver_resenas'),
    path('resenas/veterinarios/', lista_veterinarios_resenas, name='lista_veterinarios_resenas'),
    path('resenas/mis-resenas/', mis_resenas, name='mis_resenas'),
    path('resenas/editar/<int:resena_id>/', editar_resena, name='editar_resena'),
    path('resenas/eliminar/<int:resena_id>/', eliminar_resena, name='eliminar_resena'),
    
    # ==================== CHAT ====================
    path('chat/', lista_chats, name='lista_chats'),
    path('chat/<int:chat_id>/', ver_chat, name='ver_chat'),
    path('chat/iniciar/<int:veterinario_id>/', iniciar_chat, name='iniciar_chat'),
    
    # ==================== PERFIL ====================
    path('perfil/', views.mi_perfil, name='mi_perfil'),
    path('perfil/editar/', editar_perfil, name='editar_perfil'),
    
    # ==================== CARRITO DE COMPRAS ====================
    path('carrito/', ver_carrito, name='ver_carrito'),
    path('carrito/agregar/<int:producto_id>/', agregar_al_carrito, name='agregar_al_carrito'),
    path('carrito/actualizar/<int:item_id>/', actualizar_cantidad_carrito, name='actualizar_cantidad_carrito'),
    path('carrito/eliminar/<int:item_id>/', eliminar_del_carrito, name='eliminar_del_carrito'),
    path('carrito/vaciar/', vaciar_carrito, name='vaciar_carrito'),
    path('carrito/procesar/', procesar_compra, name='procesar_compra'),
    
    # ==================== COMPRAS Y FACTURACIÓN ====================
    path('compras/', historial_compras, name='historial_compras'),
    path('compras/pdf/<int:venta_id>/', generar_pdf_compra, name='generar_pdf_compra'),
    path('compras/enviar-email/<int:venta_id>/', enviar_pdf_email, name='enviar_pdf_email'),
    
    # ==================== HISTORIALES MÉDICOS (VETERINARIO) ====================
    path('historiales/', lista_historiales, name='lista_historiales'),
    path('historiales/crear/', crear_historial, name='crear_historial'),
    
    # ==================== ADMIN ====================
    path('admin/usuarios/', views.gestionar_usuarios, name='gestionar_usuarios'),
    path('admin/crear-veterinario/', crear_veterinario, name='crear_veterinario'),
    path('admin/ventas/', lista_ventas, name='lista_ventas'),
    
    # ==================== CONFIGURACIÓN ====================
    path('configuracion/', configuracion, name='configuracion'),
    
    # ==================== MENSAJERÍA (LEGACY) ====================
    path('mensajes/', views.mensajes, name='mensajes'),
]
