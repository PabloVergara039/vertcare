"""
Sistema de recuperación de contraseña con código por email
"""
from django.shortcuts import render, redirect
from django.contrib.auth import login
from django.contrib import messages
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
import random
import string

from .models import Usuario


# Modelo para códigos de recuperación (agregar a models.py)
"""
class CodigoRecuperacion(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    codigo = models.CharField(max_length=6)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    usado = models.BooleanField(default=False)
    
    def esta_vigente(self):
        # Código válido por 15 minutos
        return (timezone.now() - self.fecha_creacion) < timedelta(minutes=15)
"""


def generar_codigo():
    """Genera un código de 6 dígitos"""
    return ''.join(random.choices(string.digits, k=6))


def olvidar_contrasena(request):
    """Vista para solicitar recuperación de contraseña"""
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        
        try:
            usuario = Usuario.objects.get(email=email, activo=True)
            
            # Generar código
            codigo = generar_codigo()
            
            # Guardar código en sesión temporal (o en modelo CodigoRecuperacion)
            request.session['codigo_recuperacion'] = codigo
            request.session['email_recuperacion'] = email
            request.session['codigo_creado'] = timezone.now().isoformat()
            
            # Enviar email
            asunto = 'VetCare - Código de Recuperación de Contraseña'
            mensaje = f"""
Hola {usuario.first_name},

Has solicitado recuperar tu contraseña en VetCare.

Tu código de verificación es: {codigo}

Este código es válido por 15 minutos.

Si no solicitaste este cambio, ignora este mensaje.

Saludos,
Equipo VetCare
            """
            
            send_mail(
                asunto,
                mensaje,
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )
            
            messages.success(request, f'Se ha enviado un código de verificación a {email}')
            return redirect('verificar_codigo')
            
        except Usuario.DoesNotExist:
            messages.error(request, 'No existe una cuenta con ese correo electrónico.')
        except Exception as e:
            messages.error(request, f'Error al enviar el correo: {str(e)}')
    
    return render(request, 'VetCareApp/auth/olvidar_contrasena.html')


def verificar_codigo(request):
    """Vista para verificar el código recibido"""
    if 'email_recuperacion' not in request.session:
        messages.error(request, 'Sesión inválida. Por favor, solicita un nuevo código.')
        return redirect('olvidar_contrasena')
    
    if request.method == 'POST':
        codigo_ingresado = request.POST.get('codigo', '').strip()
        codigo_correcto = request.session.get('codigo_recuperacion')
        
        # Verificar si el código está vigente (15 minutos)
        codigo_creado = request.session.get('codigo_creado')
        if codigo_creado:
            from datetime import datetime
            tiempo_creacion = datetime.fromisoformat(codigo_creado)
            if (timezone.now() - tiempo_creacion) > timedelta(minutes=15):
                messages.error(request, 'El código ha expirado. Solicita uno nuevo.')
                return redirect('olvidar_contrasena')
        
        if codigo_ingresado == codigo_correcto:
            request.session['codigo_verificado'] = True
            return redirect('nueva_contrasena')
        else:
            messages.error(request, 'Código incorrecto. Intenta de nuevo.')
    
    email = request.session.get('email_recuperacion', '')
    return render(request, 'VetCareApp/auth/verificar_codigo.html', {'email': email})


def nueva_contrasena(request):
    """Vista para establecer nueva contraseña"""
    if not request.session.get('codigo_verificado'):
        messages.error(request, 'Debes verificar el código primero.')
        return redirect('olvidar_contrasena')
    
    if request.method == 'POST':
        password1 = request.POST.get('password1')
        password2 = request.POST.get('password2')
        
        if password1 != password2:
            messages.error(request, 'Las contraseñas no coinciden.')
        elif len(password1) < 8:
            messages.error(request, 'La contraseña debe tener al menos 8 caracteres.')
        else:
            try:
                email = request.session.get('email_recuperacion')
                usuario = Usuario.objects.get(email=email)
                usuario.set_password(password1)
                usuario.save()
                
                # Limpiar sesión
                del request.session['codigo_recuperacion']
                del request.session['email_recuperacion']
                del request.session['codigo_creado']
                del request.session['codigo_verificado']
                
                messages.success(request, '¡Contraseña cambiada exitosamente! Ya puedes iniciar sesión.')
                return redirect('login')
                
            except Exception as e:
                messages.error(request, f'Error al cambiar la contraseña: {str(e)}')
    
    return render(request, 'VetCareApp/auth/nueva_contrasena.html')
