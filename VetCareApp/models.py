from django.db import models
from django.contrib.auth.models import AbstractUser
from django.core.validators import RegexValidator


class Usuario(AbstractUser):
    """
    Modelo de usuario personalizado para el sistema VetCare
    """
    ROLES = (
        ('cliente', 'Cliente'),
        ('veterinario', 'Veterinario'),
        ('admin', 'Administrador'),
    )
    
    rol = models.CharField(max_length=20, choices=ROLES, default='cliente')
    rut = models.CharField(
        max_length=12,
        unique=True,
        validators=[RegexValidator(
            regex=r'^\d{7,8}-[\dkK]$',
            message='Formato de RUT inválido. Debe ser: 12345678-9'
        )]
    )
    telefono = models.CharField(max_length=15, blank=True, null=True)
    direccion = models.TextField(blank=True, null=True)
    fecha_nacimiento = models.DateField(blank=True, null=True)
    foto_perfil = models.ImageField(upload_to='perfiles/', blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'
        ordering = ['-fecha_registro']
    
    def __str__(self):
        return f"{self.get_full_name()} ({self.get_rol_display()})"


class Mascota(models.Model):
    """
    Modelo para las mascotas registradas en el sistema
    """
    ESPECIES = (
        ('perro', 'Perro'),
        ('gato', 'Gato'),
        ('ave', 'Ave'),
        ('roedor', 'Roedor'),
        ('reptil', 'Reptil'),
        ('otro', 'Otro'),
    )
    
    SEXOS = (
        ('macho', 'Macho'),
        ('hembra', 'Hembra'),
    )
    
    propietario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='mascotas')
    nombre = models.CharField(max_length=100)
    especie = models.CharField(max_length=20, choices=ESPECIES)
    raza = models.CharField(max_length=100)
    sexo = models.CharField(max_length=10, choices=SEXOS)
    fecha_nacimiento = models.DateField()
    color = models.CharField(max_length=50)
    peso = models.DecimalField(max_digits=5, decimal_places=2, help_text='Peso en kilogramos')
    microchip = models.CharField(max_length=50, blank=True, null=True, unique=True)
    foto = models.ImageField(upload_to='mascotas/', blank=True, null=True)
    esterilizado = models.BooleanField(default=False)
    alergias = models.TextField(blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Mascota'
        verbose_name_plural = 'Mascotas'
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.nombre} ({self.get_especie_display()}) - {self.propietario.get_full_name()}"


class Servicio(models.Model):
    """
    Modelo para los servicios veterinarios ofrecidos
    """
    CATEGORIAS = (
        ('consulta', 'Consulta General'),
        ('vacunacion', 'Vacunación'),
        ('cirugia', 'Cirugía'),
        ('urgencia', 'Urgencia'),
        ('peluqueria', 'Peluquería'),
        ('laboratorio', 'Laboratorio'),
        ('otro', 'Otro'),
    )
    
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    precio = models.DecimalField(max_digits=10, decimal_places=2)
    duracion_estimada = models.IntegerField(help_text='Duración en minutos')
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Servicio'
        verbose_name_plural = 'Servicios'
        ordering = ['categoria', 'nombre']
    
    def __str__(self):
        # Formato chileno: punto como separador de miles, sin decimales
        precio_formateado = f"${int(self.precio):,}".replace(',', '.')
        return f"{self.nombre} - {precio_formateado}"
    
    def get_precio_formateado(self):
        """Retorna el precio en formato chileno: $12.000"""
        return f"${int(self.precio):,}".replace(',', '.')


class Cita(models.Model):
    """
    Modelo para las citas veterinarias
    """
    ESTADOS = (
        ('pendiente', 'Pendiente'),
        ('confirmada', 'Confirmada'),
        ('en_atencion', 'En Atención'),
        ('completada', 'Completada'),
        ('cancelada', 'Cancelada'),
        ('no_asistio', 'No Asistió'),
    )
    
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name='citas')
    veterinario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='citas_veterinario', limit_choices_to={'rol': 'veterinario'})
    servicio = models.ForeignKey(Servicio, on_delete=models.SET_NULL, null=True)
    fecha_hora = models.DateTimeField()
    motivo = models.TextField()
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    observaciones = models.TextField(blank=True, null=True)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    # Campos para gestión de cancelación/reprogramación
    razon_cancelacion = models.TextField(blank=True, null=True, help_text='Razón por la que se canceló la cita')
    cancelada_por = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='citas_canceladas')
    fecha_cancelacion = models.DateTimeField(blank=True, null=True)
    reprogramada_desde = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='citas_reprogramadas')
    
    class Meta:
        verbose_name = 'Cita'
        verbose_name_plural = 'Citas'
        ordering = ['-fecha_hora']
    
    def __str__(self):
        return f"Cita {self.id} - {self.mascota.nombre} - {self.fecha_hora.strftime('%d/%m/%Y %H:%M')}"
    
    def puede_reprogramar(self):
        """Verifica si la cita puede ser reprogramada (al menos 6 horas antes)"""
        from django.utils import timezone
        from datetime import timedelta
        
        # Solo citas pendientes o confirmadas pueden reprogramarse
        if self.estado not in ['pendiente', 'confirmada']:
            return False
        
        # Debe ser al menos 6 horas antes de la cita
        tiempo_limite = self.fecha_hora - timedelta(hours=6)
        return timezone.now() < tiempo_limite
    
    def puede_cancelar(self):
        """Verifica si la cita puede ser cancelada (al menos 6 horas antes)"""
        from django.utils import timezone
        from datetime import timedelta
        
        # Solo citas pendientes o confirmadas pueden cancelarse
        if self.estado not in ['pendiente', 'confirmada']:
            return False
        
        # Debe ser al menos 6 horas antes de la cita
        tiempo_limite = self.fecha_hora - timedelta(hours=6)
        return timezone.now() < tiempo_limite
    
    def puede_dejar_resena(self):
        """Verifica si se puede dejar reseña (solo después de cita completada)"""
        return self.estado == 'completada'


class HistorialMedico(models.Model):
    """
    Modelo para el historial médico de las mascotas
    """
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name='historial_medico')
    cita = models.ForeignKey(Cita, on_delete=models.SET_NULL, null=True, blank=True)
    veterinario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, limit_choices_to={'rol': 'veterinario'})
    fecha = models.DateTimeField(auto_now_add=True)
    diagnostico = models.TextField()
    sintomas = models.TextField()
    tratamiento = models.TextField()
    medicamentos = models.TextField(blank=True, null=True)
    examenes_realizados = models.TextField(blank=True, null=True)
    peso = models.DecimalField(max_digits=5, decimal_places=2, help_text='Peso en kilogramos')
    temperatura = models.DecimalField(max_digits=4, decimal_places=1, blank=True, null=True, help_text='Temperatura en °C')
    proxima_visita = models.DateField(blank=True, null=True)
    archivos_adjuntos = models.FileField(upload_to='historial/', blank=True, null=True)
    observaciones = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Historial Médico'
        verbose_name_plural = 'Historiales Médicos'
        ordering = ['-fecha']
    
    def __str__(self):
        return f"Historial {self.mascota.nombre} - {self.fecha.strftime('%d/%m/%Y')}"


class Resena(models.Model):
    """
    Modelo para reseñas de servicios veterinarios
    """
    CALIFICACIONES = (
        (1, '⭐ Muy malo'),
        (2, '⭐⭐ Malo'),
        (3, '⭐⭐⭐ Regular'),
        (4, '⭐⭐⭐⭐ Bueno'),
        (5, '⭐⭐⭐⭐⭐ Excelente'),
    )
    
    cita = models.OneToOneField(Cita, on_delete=models.CASCADE, related_name='resena')
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='resenas')
    veterinario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='resenas_recibidas', limit_choices_to={'rol': 'veterinario'})
    calificacion = models.IntegerField(choices=CALIFICACIONES)
    comentario = models.TextField()
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    moderada = models.BooleanField(default=True, help_text='Si es False, está oculta por moderación')
    
    class Meta:
        verbose_name = 'Reseña'
        verbose_name_plural = 'Reseñas'
        ordering = ['-fecha_creacion']
    
    def __str__(self):
        return f"Reseña de {self.usuario.get_full_name()} - {self.calificacion}⭐"
    
    def get_estrellas_html(self):
        """Retorna las estrellas en HTML"""
        estrellas_llenas = '⭐' * self.calificacion
        estrellas_vacias = '☆' * (5 - self.calificacion)
        return estrellas_llenas + estrellas_vacias


class Vacuna(models.Model):
    """
    Modelo para el control de vacunas
    """
    mascota = models.ForeignKey(Mascota, on_delete=models.CASCADE, related_name='vacunas')
    nombre_vacuna = models.CharField(max_length=200)
    fecha_aplicacion = models.DateField()
    fecha_proxima_dosis = models.DateField(blank=True, null=True)
    veterinario = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, limit_choices_to={'rol': 'veterinario'})
    lote = models.CharField(max_length=100)
    laboratorio = models.CharField(max_length=200)
    observaciones = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Vacuna'
        verbose_name_plural = 'Vacunas'
        ordering = ['-fecha_aplicacion']
    
    def __str__(self):
        return f"{self.nombre_vacuna} - {self.mascota.nombre} ({self.fecha_aplicacion})"


class ProductoInventario(models.Model):
    """
    Modelo para el inventario de productos (medicamentos, alimentos, accesorios)
    """
    CATEGORIAS = (
        ('medicamento', 'Medicamento'),
        ('alimento', 'Alimento'),
        ('accesorio', 'Accesorio'),
        ('higiene', 'Higiene'),
        ('juguete', 'Juguete'),
        ('otro', 'Otro'),
    )
    
    codigo = models.CharField(max_length=50, unique=True)
    nombre = models.CharField(max_length=200)
    descripcion = models.TextField()
    categoria = models.CharField(max_length=20, choices=CATEGORIAS)
    marca = models.CharField(max_length=100, blank=True, null=True)
    precio_compra = models.DecimalField(max_digits=10, decimal_places=2)
    precio_venta = models.DecimalField(max_digits=10, decimal_places=2)
    stock = models.IntegerField(default=0)
    stock_minimo = models.IntegerField(default=5)
    fecha_vencimiento = models.DateField(blank=True, null=True)
    proveedor = models.CharField(max_length=200, blank=True, null=True)
    foto = models.ImageField(upload_to='productos/', blank=True, null=True)
    activo = models.BooleanField(default=True)
    fecha_registro = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Producto de Inventario'
        verbose_name_plural = 'Productos de Inventario'
        ordering = ['nombre']
    
    def __str__(self):
        return f"{self.codigo} - {self.nombre} (Stock: {self.stock})"
    
    @property
    def necesita_reposicion(self):
        return self.stock <= self.stock_minimo
    
    def get_precio_venta_formateado(self):
        """Retorna el precio de venta en formato chileno: $12.000"""
        return f"${int(self.precio_venta):,}".replace(',', '.')
    
    def get_precio_compra_formateado(self):
        """Retorna el precio de compra en formato chileno: $12.000"""
        return f"${int(self.precio_compra):,}".replace(',', '.')


class Venta(models.Model):
    """
    Modelo para registrar las ventas (boletas/facturas)
    """
    TIPOS_DOCUMENTO = (
        ('boleta', 'Boleta'),
        ('factura', 'Factura'),
    )
    
    METODOS_PAGO = (
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia'),
    )
    
    numero_documento = models.CharField(max_length=50, unique=True)
    tipo_documento = models.CharField(max_length=10, choices=TIPOS_DOCUMENTO)
    cliente = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='compras')
    fecha = models.DateTimeField(auto_now_add=True)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    descuento = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    iva = models.DecimalField(max_digits=10, decimal_places=2)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    metodo_pago = models.CharField(max_length=20, choices=METODOS_PAGO)
    vendedor = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, related_name='ventas_realizadas')
    observaciones = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Venta'
        verbose_name_plural = 'Ventas'
        ordering = ['-fecha']
    
    def __str__(self):
        return f"{self.get_tipo_documento_display()} {self.numero_documento} - ${self.total}"


class DetalleVenta(models.Model):
    """
    Modelo para los detalles de cada venta
    """
    venta = models.ForeignKey(Venta, on_delete=models.CASCADE, related_name='detalles')
    producto = models.ForeignKey(ProductoInventario, on_delete=models.SET_NULL, null=True)
    servicio = models.ForeignKey(Servicio, on_delete=models.SET_NULL, null=True, blank=True)
    descripcion = models.CharField(max_length=200)
    cantidad = models.IntegerField(default=1)
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    
    class Meta:
        verbose_name = 'Detalle de Venta'
        verbose_name_plural = 'Detalles de Ventas'
    
    def __str__(self):
        return f"{self.descripcion} x{self.cantidad} - ${self.subtotal}"
    
    def save(self, *args, **kwargs):
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)


class MascotaAdopcion(models.Model):
    """
    Modelo para mascotas disponibles para adopción (separado de mascotas de clientes)
    """
    ESPECIES = (
        ('perro', 'Perro'),
        ('gato', 'Gato'),
        ('ave', 'Ave'),
        ('roedor', 'Roedor'),
        ('reptil', 'Reptil'),
        ('otro', 'Otro'),
    )
    
    SEXOS = (
        ('macho', 'Macho'),
        ('hembra', 'Hembra'),
    )
    
    ESTADOS = (
        ('disponible', 'Disponible'),
        ('en_proceso', 'En Proceso'),
        ('adoptada', 'Adoptada'),
    )
    
    TAMANOS = (
        ('pequeno', 'Pequeño'),
        ('mediano', 'Mediano'),
        ('grande', 'Grande'),
    )
    
    nombre = models.CharField(max_length=100)
    especie = models.CharField(max_length=20, choices=ESPECIES)
    raza = models.CharField(max_length=100)
    sexo = models.CharField(max_length=10, choices=SEXOS)
    edad_aproximada = models.IntegerField(help_text='Edad en meses')
    tamano = models.CharField(max_length=10, choices=TAMANOS)
    color = models.CharField(max_length=50)
    peso = models.DecimalField(max_digits=5, decimal_places=2, help_text='Peso en kilogramos')
    descripcion = models.TextField(help_text='Historia y personalidad de la mascota')
    foto_principal = models.ImageField(upload_to='adopciones/')
    foto_2 = models.ImageField(upload_to='adopciones/', blank=True, null=True)
    foto_3 = models.ImageField(upload_to='adopciones/', blank=True, null=True)
    esterilizado = models.BooleanField(default=False)
    vacunado = models.BooleanField(default=False)
    desparasitado = models.BooleanField(default=False)
    caracter = models.TextField(help_text='Descripción del carácter: sociable, tranquilo, juguetón, etc.')
    compatible_ninos = models.BooleanField(default=True)
    compatible_perros = models.BooleanField(default=True)
    compatible_gatos = models.BooleanField(default=True)
    necesidades_especiales = models.TextField(blank=True, null=True)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='disponible')
    veterinario_encargado = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, limit_choices_to={'rol': 'veterinario'})
    fecha_ingreso = models.DateTimeField(auto_now_add=True)
    fecha_adopcion = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Mascota en Adopción'
        verbose_name_plural = 'Mascotas en Adopción'
        ordering = ['-fecha_ingreso']
    
    @property
    def estado_color(self):
        """Retorna el color del badge según el estado"""
        colores = {
            'disponible': 'success',
            'en_proceso': 'warning',
            'adoptado': 'info',
            'no_apto': 'secondary'
        }
        return colores.get(self.estado, 'secondary')
    
    def __str__(self):
        return f"{self.nombre} ({self.get_especie_display()}) - {self.get_estado_display()}"


class SolicitudAdopcion(models.Model):
    """
    Modelo para las solicitudes de adopción con formulario completo
    """
    ESTADOS = (
        ('pendiente', 'Pendiente de Revisión'),
        ('en_revision', 'En Revisión'),
        ('aprobada', 'Aprobada'),
        ('rechazada', 'Rechazada'),
        ('completada', 'Completada'),
    )
    
    TIPOS_VIVIENDA = (
        ('casa', 'Casa'),
        ('departamento', 'Departamento'),
        ('otro', 'Otro'),
    )
    
    TIPOS_PROPIEDAD = (
        ('propia', 'Propia'),
        ('arrendada', 'Arrendada'),
    )
    
    mascota = models.ForeignKey(MascotaAdopcion, on_delete=models.CASCADE, related_name='solicitudes')
    solicitante = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='solicitudes_adopcion')
    
    # Datos personales adicionales
    edad = models.IntegerField()
    ocupacion = models.CharField(max_length=200)
    telefono_contacto = models.CharField(max_length=15)
    email_contacto = models.EmailField()
    
    # Información de vivienda
    tipo_vivienda = models.CharField(max_length=20, choices=TIPOS_VIVIENDA)
    tipo_propiedad = models.CharField(max_length=20, choices=TIPOS_PROPIEDAD)
    tiene_patio = models.BooleanField(default=False)
    tamano_vivienda = models.CharField(max_length=100, help_text='Ej: 80m², 2 dormitorios')
    direccion_completa = models.TextField()
    
    # Experiencia con mascotas
    tiene_mascotas_actuales = models.BooleanField(default=False)
    descripcion_mascotas_actuales = models.TextField(blank=True, null=True, help_text='Especies, edades, nombres')
    experiencia_previa = models.TextField(help_text='Experiencia previa con mascotas')
    
    # Información familiar
    cantidad_adultos = models.IntegerField(default=1)
    cantidad_ninos = models.IntegerField(default=0)
    edades_ninos = models.CharField(max_length=100, blank=True, null=True)
    todos_estan_acuerdo = models.BooleanField(help_text='¿Todos en el hogar están de acuerdo con la adopción?')
    
    # Cuidados
    quien_cuidara = models.CharField(max_length=200, help_text='¿Quién será el responsable principal?')
    tiempo_disponible = models.TextField(help_text='¿Cuánto tiempo pueden dedicarle diariamente?')
    presupuesto_mensual = models.DecimalField(max_digits=10, decimal_places=2, help_text='Presupuesto estimado para cuidados')
    plan_vacaciones = models.TextField(help_text='¿Qué harán con la mascota durante las vacaciones?')
    
    # Motivación
    motivo_adopcion = models.TextField(help_text='¿Por qué desean adoptar esta mascota?')
    conoce_responsabilidades = models.BooleanField(help_text='¿Entiende las responsabilidades de tener una mascota?')
    
    # Referencias
    referencia_nombre = models.CharField(max_length=200)
    referencia_telefono = models.CharField(max_length=15)
    referencia_relacion = models.CharField(max_length=100, help_text='Ej: Amigo, familiar, veterinario')
    
    # Control de la solicitud
    estado = models.CharField(max_length=20, choices=ESTADOS, default='pendiente')
    fecha_solicitud = models.DateTimeField(auto_now_add=True)
    fecha_revision = models.DateTimeField(blank=True, null=True)
    fecha_respuesta = models.DateTimeField(blank=True, null=True)
    veterinario_revisor = models.ForeignKey(Usuario, on_delete=models.SET_NULL, null=True, blank=True, related_name='adopciones_revisadas', limit_choices_to={'rol': 'veterinario'})
    observaciones_veterinario = models.TextField(blank=True, null=True)
    motivo_rechazo = models.TextField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Solicitud de Adopción'
        verbose_name_plural = 'Solicitudes de Adopción'
        ordering = ['-fecha_solicitud']
    
    @property
    def estado_color(self):
        """Retorna el color del badge según el estado"""
        colores = {
            'pendiente': 'warning',
            'en_revision': 'info',
            'aprobada': 'success',
            'rechazada': 'danger',
            'completada': 'primary'
        }
        return colores.get(self.estado, 'secondary')
    
    def __str__(self):
        return f"Solicitud #{self.id} - {self.solicitante.get_full_name()} - {self.mascota.nombre} ({self.get_estado_display()})"


class Chat(models.Model):
    """
    Modelo para los chats entre clientes y veterinarios (separados por veterinario)
    """
    cliente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='chats_cliente', limit_choices_to={'rol': 'cliente'})
    veterinario = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='chats_veterinario', limit_choices_to={'rol': 'veterinario'})
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_ultimo_mensaje = models.DateTimeField(auto_now=True)
    activo = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = 'Chat'
        verbose_name_plural = 'Chats'
        ordering = ['-fecha_ultimo_mensaje']
        unique_together = ['cliente', 'veterinario']  # Un cliente solo puede tener un chat con cada veterinario
    
    def __str__(self):
        return f"Chat: {self.cliente.get_full_name()} <-> {self.veterinario.get_full_name()}"
    
    @property
    def mensajes_no_leidos_cliente(self):
        """Cuenta mensajes no leídos por el cliente"""
        return self.mensajes.filter(remitente=self.veterinario, leido=False).count()
    
    @property
    def mensajes_no_leidos_veterinario(self):
        """Cuenta mensajes no leídos por el veterinario"""
        return self.mensajes.filter(remitente=self.cliente, leido=False).count()


class Mensaje(models.Model):
    """
    Modelo para los mensajes individuales de cada chat
    """
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name='mensajes')
    remitente = models.ForeignKey(Usuario, on_delete=models.CASCADE, related_name='mensajes_enviados')
    contenido = models.TextField()
    archivo_adjunto = models.FileField(upload_to='mensajes/', blank=True, null=True)
    fecha_envio = models.DateTimeField(auto_now_add=True)
    leido = models.BooleanField(default=False)
    fecha_lectura = models.DateTimeField(blank=True, null=True)
    
    class Meta:
        verbose_name = 'Mensaje'
        verbose_name_plural = 'Mensajes'
        ordering = ['fecha_envio']
    
    def __str__(self):
        return f"Mensaje de {self.remitente.get_full_name()} - {self.fecha_envio.strftime('%d/%m/%Y %H:%M')}"
    
    def marcar_como_leido(self):
        """Marca el mensaje como leído"""
        if not self.leido:
            self.leido = True
            self.fecha_lectura = timezone.now()
            self.save()


class CodigoRecuperacion(models.Model):
    """
    Códigos temporales para recuperación de contraseña por email
    """
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    codigo = models.CharField(max_length=6)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    usado = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Código de Recuperación'
        verbose_name_plural = 'Códigos de Recuperación'
    
    def esta_valido(self):
        """Verifica si el código sigue siendo válido (15 minutos)"""
        from datetime import timedelta
        tiempo_expiracion = self.fecha_creacion + timedelta(minutes=15)
        return not self.usado and timezone.now() < tiempo_expiracion
    
    @staticmethod
    def generar_codigo():
        """Genera un código numérico de 6 dígitos"""
        import random
        import string
        return ''.join(random.choices(string.digits, k=6))


class Carrito(models.Model):
    """
    Modelo para el carrito de compras de cada usuario
    """
    usuario = models.OneToOneField(Usuario, on_delete=models.CASCADE, related_name='carrito')
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    fecha_actualizacion = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = 'Carrito'
        verbose_name_plural = 'Carritos'
    
    def __str__(self):
        return f"Carrito de {self.usuario.get_full_name()}"
    
    def get_total(self):
        """Calcula el total del carrito"""
        total = sum(item.get_subtotal() for item in self.items.all())
        return total
    
    def get_cantidad_items(self):
        """Retorna la cantidad total de items en el carrito"""
        return sum(item.cantidad for item in self.items.all())
    
    def vaciar(self):
        """Vacía todos los items del carrito"""
        self.items.all().delete()


class CarritoItem(models.Model):
    """
    Modelo para los items individuales del carrito
    """
    carrito = models.ForeignKey(Carrito, on_delete=models.CASCADE, related_name='items')
    producto = models.ForeignKey(ProductoInventario, on_delete=models.CASCADE)
    cantidad = models.IntegerField(default=1)
    fecha_agregado = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = 'Item del Carrito'
        verbose_name_plural = 'Items del Carrito'
        unique_together = ('carrito', 'producto')
    
    def __str__(self):
        return f"{self.producto.nombre} x{self.cantidad}"
    
    def get_subtotal(self):
        """Calcula el subtotal de este item"""
        return self.producto.precio_venta * self.cantidad
    
    def get_precio_unitario(self):
        """Retorna el precio unitario del producto"""
        return self.producto.precio_venta
