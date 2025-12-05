"""
Migración de datos: Crea servicios básicos iniciales
"""
from django.db import migrations


def crear_servicios_basicos(apps, schema_editor):
    """Crea servicios básicos si no existen"""
    Servicio = apps.get_model('VetCareApp', 'Servicio')
    
    servicios_basicos = [
        # CONSULTAS BÁSICAS
        {
            'nombre': 'Consulta General',
            'descripcion': 'Revisión general del estado de salud de tu mascota',
            'categoria': 'consulta',
            'precio': 15000,
            'duracion_estimada': 30,
            'activo': True,
        },
        {
            'nombre': 'Consulta de Urgencia',
            'descripcion': 'Atención inmediata para casos de emergencia',
            'categoria': 'urgencia',
            'precio': 35000,
            'duracion_estimada': 45,
            'activo': True,
        },
        
        # VACUNACIÓN
        {
            'nombre': 'Vacuna Antirrábica',
            'descripcion': 'Vacuna obligatoria contra la rabia',
            'categoria': 'vacunacion',
            'precio': 8000,
            'duracion_estimada': 15,
            'activo': True,
        },
        {
            'nombre': 'Vacuna Múltiple',
            'descripcion': 'Protección contra múltiples enfermedades',
            'categoria': 'vacunacion',
            'precio': 12000,
            'duracion_estimada': 15,
            'activo': True,
        },
        
        # CIRUGÍAS
        {
            'nombre': 'Esterilización',
            'descripcion': 'Cirugía de esterilización para mascotas',
            'categoria': 'cirugia',
            'precio': 40000,
            'duracion_estimada': 120,
            'activo': True,
        },
        {
            'nombre': 'Limpieza Dental',
            'descripcion': 'Profilaxis dental completa',
            'categoria': 'cirugia',
            'precio': 35000,
            'duracion_estimada': 90,
            'activo': True,
        },
        
        # PELUQUERÍA
        {
            'nombre': 'Baño y Secado',
            'descripcion': 'Baño completo con shampoo y secado',
            'categoria': 'peluqueria',
            'precio': 10000,
            'duracion_estimada': 60,
            'activo': True,
        },
        {
            'nombre': 'Corte de Pelo',
            'descripcion': 'Corte de pelo profesional según raza',
            'categoria': 'peluqueria',
            'precio': 15000,
            'duracion_estimada': 90,
            'activo': True,
        },
        {
            'nombre': 'Baño + Corte',
            'descripcion': 'Baño completo más corte de pelo',
            'categoria': 'peluqueria',
            'precio': 20000,
            'duracion_estimada': 120,
            'activo': True,
        },
        {
            'nombre': 'Corte de Uñas',
            'descripcion': 'Corte profesional de uñas',
            'categoria': 'peluqueria',
            'precio': 5000,
            'duracion_estimada': 15,
            'activo': True,
        },
        
        # LABORATORIO
        {
            'nombre': 'Examen de Sangre',
            'descripcion': 'Análisis de sangre completo',
            'categoria': 'laboratorio',
            'precio': 25000,
            'duracion_estimada': 30,
            'activo': True,
        },
        {
            'nombre': 'Radiografía',
            'descripcion': 'Estudio radiográfico',
            'categoria': 'laboratorio',
            'precio': 18000,
            'duracion_estimada': 30,
            'activo': True,
        },
        
        # OTROS
        {
            'nombre': 'Desparasitación',
            'descripcion': 'Aplicación de antiparasitario',
            'categoria': 'otro',
            'precio': 8000,
            'duracion_estimada': 15,
            'activo': True,
        },
        {
            'nombre': 'Microchip',
            'descripcion': 'Implantación de microchip de identificación',
            'categoria': 'otro',
            'precio': 15000,
            'duracion_estimada': 15,
            'activo': True,
        },
    ]
    
    # Crear servicios solo si no existen
    for servicio_data in servicios_basicos:
        Servicio.objects.get_or_create(
            nombre=servicio_data['nombre'],
            defaults=servicio_data
        )


def eliminar_servicios(apps, schema_editor):
    """Función para revertir la migración (opcional)"""
    pass


class Migration(migrations.Migration):

    dependencies = [
        ('VetCareApp', '0001_initial'),  # Ajusta según tu última migración
    ]

    operations = [
        migrations.RunPython(crear_servicios_basicos, eliminar_servicios),
    ]
