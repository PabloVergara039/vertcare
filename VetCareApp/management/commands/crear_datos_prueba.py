"""
Comando para crear datos de prueba completos
Uso: python manage.py crear_datos_prueba
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from VetCareApp.models import Mascota, Servicio, Cita
from django.utils import timezone
from datetime import timedelta

Usuario = get_user_model()


class Command(BaseCommand):
    help = 'Crea usuarios, mascotas y citas de prueba para testing'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.WARNING('🔧 Creando datos de prueba...'))

        # 1. CREAR VETERINARIO
        veterinario, created = Usuario.objects.get_or_create(
            username='dr_juan',
            defaults={
                'email': 'juan.perez@vetcare.cl',
                'first_name': 'Juan',
                'last_name': 'Pérez',
                'rol': 'veterinario',
                'rut': '12345678-9',
                'telefono': '+56912345678',
                'is_staff': False,
            }
        )
        if created:
            veterinario.set_password('vetcare123')
            veterinario.save()
            self.stdout.write(self.style.SUCCESS('✓ Veterinario creado: dr_juan / vetcare123'))
        else:
            self.stdout.write(self.style.WARNING('↻ Veterinario ya existe: dr_juan'))

        # 2. CREAR CLIENTE
        cliente, created = Usuario.objects.get_or_create(
            username='maria',
            defaults={
                'email': 'maria.gonzalez@gmail.com',
                'first_name': 'María',
                'last_name': 'González',
                'rol': 'cliente',
                'rut': '98765432-1',
                'telefono': '+56987654321',
                'direccion': 'Av. Libertador Bernardo O\'Higgins 1234, Santiago',
            }
        )
        if created:
            cliente.set_password('cliente123')
            cliente.save()
            self.stdout.write(self.style.SUCCESS('✓ Cliente creado: maria / cliente123'))
        else:
            self.stdout.write(self.style.WARNING('↻ Cliente ya existe: maria'))

        # 3. CREAR OTRO CLIENTE
        cliente2, created = Usuario.objects.get_or_create(
            username='carlos',
            defaults={
                'email': 'carlos.rodriguez@gmail.com',
                'first_name': 'Carlos',
                'last_name': 'Rodríguez',
                'rol': 'cliente',
                'rut': '11223344-5',
                'telefono': '+56911223344',
                'direccion': 'Calle Moneda 567, Santiago',
            }
        )
        if created:
            cliente2.set_password('cliente123')
            cliente2.save()
            self.stdout.write(self.style.SUCCESS('✓ Cliente creado: carlos / cliente123'))
        else:
            self.stdout.write(self.style.WARNING('↻ Cliente ya existe: carlos'))

        # 4. CREAR MASCOTAS
        mascotas_data = [
            {
                'propietario': cliente,
                'nombre': 'Luna',
                'especie': 'perro',
                'raza': 'Golden Retriever',
                'sexo': 'hembra',
                'fecha_nacimiento': timezone.now().date() - timedelta(days=1460),  # 4 años
                'color': 'Dorado',
                'peso': 25.5,
                'esterilizado': True,
            },
            {
                'propietario': cliente,
                'nombre': 'Max',
                'especie': 'perro',
                'raza': 'Pastor Alemán',
                'sexo': 'macho',
                'fecha_nacimiento': timezone.now().date() - timedelta(days=730),  # 2 años
                'color': 'Negro y café',
                'peso': 32.0,
                'esterilizado': False,
            },
            {
                'propietario': cliente2,
                'nombre': 'Michi',
                'especie': 'gato',
                'raza': 'Siamés',
                'sexo': 'macho',
                'fecha_nacimiento': timezone.now().date() - timedelta(days=1095),  # 3 años
                'color': 'Crema con puntas oscuras',
                'peso': 4.5,
                'esterilizado': True,
            },
            {
                'propietario': cliente2,
                'nombre': 'Pelusa',
                'especie': 'gato',
                'raza': 'Persa',
                'sexo': 'hembra',
                'fecha_nacimiento': timezone.now().date() - timedelta(days=365),  # 1 año
                'color': 'Blanco',
                'peso': 3.8,
                'esterilizado': False,
            },
        ]

        mascotas_creadas = []
        for mascota_data in mascotas_data:
            mascota, created = Mascota.objects.get_or_create(
                propietario=mascota_data['propietario'],
                nombre=mascota_data['nombre'],
                defaults=mascota_data
            )
            if created:
                mascotas_creadas.append(mascota)
                self.stdout.write(
                    self.style.SUCCESS(f'✓ Mascota creada: {mascota.nombre} ({mascota.get_especie_display()})')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'↻ Mascota ya existe: {mascota.nombre}')
                )

        # 5. CREAR CITAS DE EJEMPLO (solo si hay servicios)
        if Servicio.objects.exists() and mascotas_creadas:
            servicio = Servicio.objects.first()
            
            # Cita futura (mañana)
            cita_futura = Cita.objects.create(
                mascota=mascotas_creadas[0] if mascotas_creadas else Mascota.objects.first(),
                veterinario=veterinario,
                servicio=servicio,
                fecha_hora=timezone.now() + timedelta(days=1, hours=10),
                motivo='Control rutinario de vacunas',
                estado='pendiente',
            )
            self.stdout.write(
                self.style.SUCCESS(f'✓ Cita futura creada: {cita_futura.mascota.nombre} - {cita_futura.fecha_hora.strftime("%d/%m/%Y %H:%M")}')
            )

            # Cita completada (para poder dejar reseña)
            cita_completada = Cita.objects.create(
                mascota=mascotas_creadas[0] if mascotas_creadas else Mascota.objects.first(),
                veterinario=veterinario,
                servicio=servicio,
                fecha_hora=timezone.now() - timedelta(days=7),
                motivo='Consulta general - Check up anual',
                estado='completada',
                observaciones='Mascota en excelente estado de salud',
            )
            self.stdout.write(
                self.style.SUCCESS(f'✓ Cita completada creada (para reseña): {cita_completada.mascota.nombre}')
            )

        # RESUMEN
        self.stdout.write('\n' + '='*60)
        self.stdout.write(self.style.SUCCESS('✅ DATOS DE PRUEBA CREADOS'))
        self.stdout.write('='*60)
        self.stdout.write(self.style.SUCCESS('\n📋 USUARIOS DISPONIBLES:'))
        self.stdout.write('   🩺 Veterinario: dr_juan / vetcare123')
        self.stdout.write('   👤 Cliente 1: maria / cliente123')
        self.stdout.write('   👤 Cliente 2: carlos / cliente123')
        self.stdout.write(self.style.SUCCESS(f'\n🐾 Total Mascotas: {Mascota.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'📅 Total Citas: {Cita.objects.count()}'))
        self.stdout.write(self.style.SUCCESS(f'💉 Total Servicios: {Servicio.objects.count()}'))
        self.stdout.write('\n' + '='*60 + '\n')
