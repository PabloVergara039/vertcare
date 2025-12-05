"""
Script de prueba para verificar que el sistema de email funciona correctamente
"""

from django.core.mail import send_mail
from django.conf import settings

print("="*70)
print("PRUEBA DE CONFIGURACIÓN DE EMAIL - VETCARE")
print("="*70)
print()

print(f"📧 Correo configurado: {settings.EMAIL_HOST_USER}")
print(f"🌐 Servidor SMTP: {settings.EMAIL_HOST}:{settings.EMAIL_PORT}")
print(f"🔒 TLS activado: {settings.EMAIL_USE_TLS}")
print()

# Solicitar email de destino
email_destino = input("Ingresa tu email para recibir el mensaje de prueba: ")

print()
print("📤 Enviando email de prueba...")
print()

try:
    resultado = send_mail(
        subject='Prueba de Email - VetCare',
        message='¡Hola! Este es un mensaje de prueba del sistema VetCare.\n\n'
                'Si recibes este correo, significa que la configuración de email '
                'está funcionando correctamente.\n\n'
                'Saludos,\n'
                'Equipo VetCare',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[email_destino],
        fail_silently=False,
    )
    
    if resultado == 1:
        print("✅ ¡EMAIL ENVIADO EXITOSAMENTE!")
        print()
        print(f"Revisa tu bandeja de entrada: {email_destino}")
        print("(También revisa la carpeta de SPAM por si acaso)")
    else:
        print("❌ El email no se pudo enviar")
        
except Exception as e:
    print("❌ ERROR al enviar el email:")
    print(f"   {str(e)}")
    print()
    print("Posibles causas:")
    print("  1. Contraseña de aplicación incorrecta")
    print("  2. Sin conexión a internet")
    print("  3. Puerto 587 bloqueado por firewall")

print()
print("="*70)
