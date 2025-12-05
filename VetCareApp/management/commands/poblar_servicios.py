"""
Comando para poblar la base de datos con servicios iniciales
Uso: python manage.py poblar_servicios
"""
from django.core.management.base import BaseCommand
from VetCareApp.models import Servicio


class Command(BaseCommand):
    help = 'Crea servicios iniciales con precios en pesos chilenos'

    def handle(self, *args, **kwargs):
        servicios = [
            # CONSULTAS
            {
                'nombre': 'Consulta General',
                'descripcion': 'Revisión general del estado de salud de tu mascota. Incluye examen físico completo.',
                'categoria': 'consulta',
                'precio': 15000,
                'duracion_estimada': 30,
            },
            {
                'nombre': 'Consulta de Urgencia',
                'descripcion': 'Atención inmediata para casos de emergencia. Disponible 24/7.',
                'categoria': 'urgencia',
                'precio': 35000,
                'duracion_estimada': 45,
            },
            {
                'nombre': 'Control Post-Operatorio',
                'descripcion': 'Seguimiento después de cirugía. Incluye revisión de herida y retiro de puntos.',
                'categoria': 'consulta',
                'precio': 12000,
                'duracion_estimada': 20,
            },
            
            # VACUNACIÓN
            {
                'nombre': 'Vacuna Antirrábica',
                'descripcion': 'Vacuna obligatoria contra la rabia. Incluye certificado.',
                'categoria': 'vacunacion',
                'precio': 8000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Vacuna Múltiple (Óctuple/Séxtuple)',
                'descripcion': 'Protección contra múltiples enfermedades (Distemper, Parvovirus, etc.).',
                'categoria': 'vacunacion',
                'precio': 12000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Vacuna Triple Felina',
                'descripcion': 'Protección para gatos contra Calicivirus, Panleucopenia y Rinotraqueítis.',
                'categoria': 'vacunacion',
                'precio': 10000,
                'duracion_estimada': 15,
            },
            
            # CIRUGÍAS
            {
                'nombre': 'Esterilización Canina',
                'descripcion': 'Cirugía de esterilización para perros. Incluye anestesia y medicamentos post-operatorios.',
                'categoria': 'cirugia',
                'precio': 45000,
                'duracion_estimada': 120,
            },
            {
                'nombre': 'Esterilización Felina',
                'descripcion': 'Cirugía de esterilización para gatos. Incluye anestesia y medicamentos.',
                'categoria': 'cirugia',
                'precio': 35000,
                'duracion_estimada': 90,
            },
            {
                'nombre': 'Limpieza Dental',
                'descripcion': 'Profilaxis dental con ultrasonido. Incluye anestesia.',
                'categoria': 'cirugia',
                'precio': 40000,
                'duracion_estimada': 90,
            },
            {
                'nombre': 'Cirugía Menor',
                'descripcion': 'Procedimientos menores como extracción de tumores pequeños, suturas, etc.',
                'categoria': 'cirugia',
                'precio': 55000,
                'duracion_estimada': 60,
            },
            
            # LABORATORIO
            {
                'nombre': 'Examen de Sangre Completo',
                'descripcion': 'Hemograma completo con perfil bioquímico.',
                'categoria': 'laboratorio',
                'precio': 25000,
                'duracion_estimada': 30,
            },
            {
                'nombre': 'Examen de Orina',
                'descripcion': 'Análisis completo de orina.',
                'categoria': 'laboratorio',
                'precio': 12000,
                'duracion_estimada': 20,
            },
            {
                'nombre': 'Test de Parásitos',
                'descripcion': 'Detección de parásitos internos.',
                'categoria': 'laboratorio',
                'precio': 15000,
                'duracion_estimada': 20,
            },
            {
                'nombre': 'Radiografía',
                'descripcion': 'Estudio radiográfico digital. Precio por placa.',
                'categoria': 'laboratorio',
                'precio': 18000,
                'duracion_estimada': 30,
            },
            {
                'nombre': 'Ecografía Abdominal',
                'descripcion': 'Estudio ecográfico completo de abdomen.',
                'categoria': 'laboratorio',
                'precio': 30000,
                'duracion_estimada': 45,
            },
            
            # PELUQUERÍA
            {
                'nombre': 'Baño y Secado',
                'descripcion': 'Baño completo con shampoo medicado, secado y cepillado.',
                'categoria': 'peluqueria',
                'precio': 10000,
                'duracion_estimada': 60,
            },
            {
                'nombre': 'Baño y Corte de Pelo',
                'descripcion': 'Baño completo + corte de pelo según raza.',
                'categoria': 'peluqueria',
                'precio': 18000,
                'duracion_estimada': 90,
            },
            {
                'nombre': 'Corte de Uñas',
                'descripcion': 'Corte profesional de uñas.',
                'categoria': 'peluqueria',
                'precio': 5000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Limpieza de Oídos',
                'descripcion': 'Limpieza profesional de oídos.',
                'categoria': 'peluqueria',
                'precio': 6000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Paquete Spa Completo',
                'descripcion': 'Baño, corte, uñas, oídos y perfume. Incluye todo.',
                'categoria': 'peluqueria',
                'precio': 25000,
                'duracion_estimada': 120,
            },
            
            # OTROS
            {
                'nombre': 'Desparasitación Interna',
                'descripcion': 'Aplicación de antiparasitario interno.',
                'categoria': 'otro',
                'precio': 8000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Desparasitación Externa',
                'descripcion': 'Aplicación de pipeta antipulgas y garrapatas.',
                'categoria': 'otro',
                'precio': 10000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Microchip',
                'descripcion': 'Implantación de microchip de identificación. Incluye registro.',
                'categoria': 'otro',
                'precio': 15000,
                'duracion_estimada': 15,
            },
            {
                'nombre': 'Certificado Médico',
                'descripcion': 'Emisión de certificado de salud para viajes.',
                'categoria': 'otro',
                'precio': 10000,
                'duracion_estimada': 20,
            },
        ]

        creados = 0
        actualizados = 0

        for servicio_data in servicios:
            servicio, created = Servicio.objects.get_or_create(
                nombre=servicio_data['nombre'],
                defaults=servicio_data
            )
            
            if created:
                creados += 1
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Creado: {servicio.nombre} - ${servicio.get_precio_formateado()}')
                )
            else:
                # Actualizar si ya existe
                for key, value in servicio_data.items():
                    setattr(servicio, key, value)
                servicio.save()
                actualizados += 1
                self.stdout.write(
                    self.style.WARNING(f'↻ Actualizado: {servicio.nombre} - ${servicio.get_precio_formateado()}')
                )

        self.stdout.write(
            self.style.SUCCESS(f'\n✅ Proceso completado: {creados} creados, {actualizados} actualizados')
        )
        self.stdout.write(
            self.style.SUCCESS(f'📊 Total de servicios en sistema: {Servicio.objects.count()}')
        )
