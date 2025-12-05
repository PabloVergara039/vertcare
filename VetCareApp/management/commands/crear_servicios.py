"""
Comando para crear servicios predefinidos en el sistema
"""
from django.core.management.base import BaseCommand
from VetCareApp.models import Servicio


class Command(BaseCommand):
    help = 'Crea servicios predefinidos para el sistema VetCare'

    def handle(self, *args, **kwargs):
        servicios = [
            {
                'nombre': 'Consulta General',
                'descripcion': 'Revisión médica general de la mascota',
                'categoria': 'consulta',
                'precio': 15000,
                'duracion_estimada': 30
            },
            {
                'nombre': 'Vacunación',
                'descripcion': 'Aplicación de vacunas según calendario',
                'categoria': 'vacunacion',
                'precio': 12000,
                'duracion_estimada': 20
            },
            {
                'nombre': 'Desparasitación',
                'descripcion': 'Tratamiento antiparasitario interno y externo',
                'categoria': 'consulta',
                'precio': 10000,
                'duracion_estimada': 15
            },
            {
                'nombre': 'Control de Salud',
                'descripcion': 'Chequeo preventivo completo',
                'categoria': 'consulta',
                'precio': 20000,
                'duracion_estimada': 40
            },
            {
                'nombre': 'Peluquería y Baño',
                'descripcion': 'Servicio de estética y aseo para mascotas',
                'categoria': 'peluqueria',
                'precio': 18000,
                'duracion_estimada': 60
            },
            {
                'nombre': 'Corte de Uñas',
                'descripcion': 'Recorte profesional de uñas',
                'categoria': 'peluqueria',
                'precio': 5000,
                'duracion_estimada': 15
            },
            {
                'nombre': 'Exámenes de Laboratorio',
                'descripcion': 'Análisis clínicos y diagnóstico',
                'categoria': 'laboratorio',
                'precio': 25000,
                'duracion_estimada': 30
            },
            {
                'nombre': 'Radiografía',
                'descripcion': 'Estudio radiográfico',
                'categoria': 'laboratorio',
                'precio': 30000,
                'duracion_estimada': 45
            },
            {
                'nombre': 'Ecografía',
                'descripcion': 'Examen por ultrasonido',
                'categoria': 'laboratorio',
                'precio': 35000,
                'duracion_estimada': 45
            },
            {
                'nombre': 'Cirugía Menor',
                'descripcion': 'Procedimientos quirúrgicos sencillos',
                'categoria': 'cirugia',
                'precio': 50000,
                'duracion_estimada': 90
            },
            {
                'nombre': 'Esterilización',
                'descripcion': 'Castración o esterilización',
                'categoria': 'cirugia',
                'precio': 60000,
                'duracion_estimada': 120
            },
            {
                'nombre': 'Urgencia Veterinaria',
                'descripcion': 'Atención de emergencia',
                'categoria': 'urgencia',
                'precio': 40000,
                'duracion_estimada': 60
            },
            {
                'nombre': 'Limpieza Dental',
                'descripcion': 'Profilaxis dental profesional',
                'categoria': 'consulta',
                'precio': 35000,
                'duracion_estimada': 60
            },
            {
                'nombre': 'Otro Servicio',
                'descripcion': 'Servicio personalizado',
                'categoria': 'otro',
                'precio': 15000,
                'duracion_estimada': 30
            },
        ]

        created_count = 0
        updated_count = 0

        for servicio_data in servicios:
            servicio, created = Servicio.objects.get_or_create(
                nombre=servicio_data['nombre'],
                defaults=servicio_data
            )
            
            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Servicio creado: {servicio.nombre}')
                )
            else:
                # Actualizar si ya existe
                for key, value in servicio_data.items():
                    setattr(servicio, key, value)
                servicio.save()
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f'↻ Servicio actualizado: {servicio.nombre}')
                )

        self.stdout.write(
            self.style.SUCCESS(
                f'\n✅ Proceso completado:'
                f'\n   • {created_count} servicios creados'
                f'\n   • {updated_count} servicios actualizados'
                f'\n   • {created_count + updated_count} servicios totales'
            )
        )
