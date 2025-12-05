"""
Sistema de recuperación de contraseña con código enviado por email
"""
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.mail import EmailMessage
from django.conf import settings
from django.utils import timezone
from django.db import models
from datetime import timedelta
import random
import string

# Modelo para códigos de recuperación
class CodigoRecuperacion(models.Model):
    """Códigos temporales para recuperación de contraseña"""
    usuario = models.ForeignKey('Usuario', on_delete=models.CASCADE)
    codigo = models.CharField(max_length=6)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    usado = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Código de Recuperación'
        verbose_name_plural = 'Códigos de Recuperación'
    
    def esta_valido(self):
        """Verifica si el código sigue siendo válido (15 minutos)"""
        tiempo_expiracion = self.fecha_creacion + timedelta(minutes=15)
        return not self.usado and timezone.now() < tiempo_expiracion
    
    @staticmethod
    def generar_codigo():
        """Genera un código numérico de 6 dígitos"""
        return ''.join(random.choices(string.digits, k=6))


def olvidar_contrasena(request):
    """Paso 1: Solicitar email para recuperación"""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        email = request.POST.get('email')
        
        from VetCareApp.models import Usuario
        try:
            usuario = Usuario.objects.get(email=email, activo=True)
            
            # Generar código
            codigo = CodigoRecuperacion.generar_codigo()
            CodigoRecuperacion.objects.create(
                usuario=usuario,
                codigo=codigo
            )
            
            # Enviar email con el código
            subject = 'VetCare - Recuperación de Contraseña'
            message = f'''
Hola {usuario.first_name},

Has solicitado recuperar tu contraseña en VetCare.

Tu código de verificación es: {codigo}

Este código expirará en 15 minutos.

Si no solicitaste este cambio, ignora este mensaje.

Saludos,
Equipo VetCare
            '''
            
            email_obj = EmailMessage(
                subject,
                message,
                settings.EMAIL_HOST_USER,
                [email]
            )
            
            try:
                email_obj.send(fail_silently=False)
                messages.success(request, f'Se ha enviado un código de verificación a {email}')
                # Guardar el email en la sesión para el siguiente paso
                request.session['recuperacion_email'] = email
                return redirect('verificar_codigo_recuperacion')
            except Exception as e:
                messages.error(request, f'Error al enviar el email: {str(e)}')
        
        except Usuario.DoesNotExist:
            # Por seguridad, no revelamos si el email existe o no
            messages.info(request, 'Si el email está registrado, recibirás un código de verificación.')
            return redirect('verificar_codigo_recuperacion')
    
    return render(request, 'VetCareApp/auth/olvidar_contrasena.html')


def verificar_codigo_recuperacion(request):
    """Paso 2: Verificar el código enviado por email"""
    if request.user.is_authenticated:
        return redirect('home')
    
    email = request.session.get('recuperacion_email')
    if not email:
        messages.error(request, 'Sesión expirada. Por favor, intenta nuevamente.')
        return redirect('olvidar_contrasena')
    
    if request.method == 'POST':
        codigo_ingresado = request.POST.get('codigo')
        
        from VetCareApp.models import Usuario
        try:
            usuario = Usuario.objects.get(email=email)
            codigo_obj = CodigoRecuperacion.objects.filter(
                usuario=usuario,
                codigo=codigo_ingresado,
                usado=False
            ).order_by('-fecha_creacion').first()
            
            if codigo_obj and codigo_obj.esta_valido():
                # Código válido
                codigo_obj.usado = True
                codigo_obj.save()
                request.session['recuperacion_usuario_id'] = usuario.id
                return redirect('resetear_contrasena')
            else:
                messages.error(request, 'Código inválido o expirado.')
        
        except Usuario.DoesNotExist:
            messages.error(request, 'Usuario no encontrado.')
    
    return render(request, 'VetCareApp/auth/verificar_codigo.html', {'email': email})


def resetear_contrasena(request):
    """Paso 3: Establecer nueva contraseña"""
    if request.user.is_authenticated:
        return redirect('home')
    
    usuario_id = request.session.get('recuperacion_usuario_id')
    if not usuario_id:
        messages.error(request, 'Sesión expirada. Por favor, intenta nuevamente.')
        return redirect('olvidar_contrasena')
    
    if request.method == 'POST':
        nueva_contrasena = request.POST.get('nueva_contrasena')
        confirmar_contrasena = request.POST.get('confirmar_contrasena')
        
        if nueva_contrasena != confirmar_contrasena:
            messages.error(request, 'Las contraseñas no coinciden.')
        elif len(nueva_contrasena) < 8:
            messages.error(request, 'La contraseña debe tener al menos 8 caracteres.')
        else:
            from VetCareApp.models import Usuario
            try:
                usuario = Usuario.objects.get(id=usuario_id)
                usuario.set_password(nueva_contrasena)
                usuario.save()
                
                # Limpiar la sesión
                if 'recuperacion_email' in request.session:
                    del request.session['recuperacion_email']
                if 'recuperacion_usuario_id' in request.session:
                    del request.session['recuperacion_usuario_id']
                
                messages.success(request, '¡Contraseña actualizada exitosamente! Ahora puedes iniciar sesión.')
                return redirect('login')
            
            except Usuario.DoesNotExist:
                messages.error(request, 'Error al actualizar la contraseña.')
    
    return render(request, 'VetCareApp/auth/resetear_contrasena.html')


# Agregar al models.py de VetCareApp
"""
Agregar este código al archivo models.py:

from django.db import models
from django.utils import timezone
from datetime import timedelta
import random
import string

class CodigoRecuperacion(models.Model):
    usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    codigo = models.CharField(max_length=6)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    usado = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = 'Código de Recuperación'
        verbose_name_plural = 'Códigos de Recuperación'
    
    def esta_valido(self):
        tiempo_expiracion = self.fecha_creacion + timedelta(minutes=15)
        return not self.usado and timezone.now() < tiempo_expiracion
    
    @staticmethod
    def generar_codigo():
        return ''.join(random.choices(string.digits, k=6))
"""
