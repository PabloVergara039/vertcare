"""
CONFIGURACIÓN ALTERNATIVA PARA ENVÍO DE EMAILS REALES

Si necesitas enviar emails REALES (no solo mostrarlos en consola),
REEMPLAZA la sección de EMAIL en settings.py con este código:

IMPORTANTE: Solo usa esto si realmente necesitas enviar emails.
Para desarrollo y pruebas, el backend de consola es suficiente.
"""

# ==================== OPCIÓN A: IGNORAR VERIFICACIÓN SSL ====================
# Esta opción envía emails REALES pero ignora errores de certificado
# ⚠️ SOLO para desarrollo - NO usar en producción

EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 465
EMAIL_USE_SSL = True
EMAIL_USE_TLS = False
EMAIL_HOST_USER = 'vetcarechile2025@gmail.com'
EMAIL_HOST_PASSWORD = 'oabfqgzologymtrr'
DEFAULT_FROM_EMAIL = 'VetCare Chile <vetcarechile2025@gmail.com>'
SERVER_EMAIL = 'vetcarechile2025@gmail.com'

# Configuración para ignorar verificación SSL (solución al error de certificado)
import ssl
EMAIL_SSL_CERTFILE = None
EMAIL_SSL_KEYFILE = None

# Monkey patch para ignorar verificación SSL (solo desarrollo)
import smtplib
from django.core.mail.backends.smtp import EmailBackend

class CustomEmailBackend(EmailBackend):
    def open(self):
        if self.connection:
            return False
        try:
            self.connection = smtplib.SMTP_SSL(
                self.host, 
                self.port,
                timeout=self.timeout,
                context=ssl._create_unverified_context()  # Ignora verificación SSL
            )
            if self.username and self.password:
                self.connection.login(self.username, self.password)
            return True
        except Exception as e:
            if not self.fail_silently:
                raise

# Para usar este backend, cambia EMAIL_BACKEND a:
# EMAIL_BACKEND = 'VetCare.settings.CustomEmailBackend'


# ==================== OPCIÓN B: USAR PUERTO 587 CON TLS ====================
# Alternativa: volver a intentar con TLS en puerto 587

# EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
# EMAIL_HOST = 'smtp.gmail.com'
# EMAIL_PORT = 587
# EMAIL_USE_TLS = True
# EMAIL_USE_SSL = False
# EMAIL_HOST_USER = 'vetcarechile2025@gmail.com'
# EMAIL_HOST_PASSWORD = 'oabfqgzologymtrr'
# DEFAULT_FROM_EMAIL = 'VetCare Chile <vetcarechile2025@gmail.com>'
# SERVER_EMAIL = 'vetcarechile2025@gmail.com'


# ==================== OPCIÓN C: BACKEND DE CONSOLA ====================
# La opción más simple y sin problemas (actual)

# EMAIL_BACKEND = 'django.core.mail.backends.console.EmailBackend'
# EMAIL_HOST_USER = 'vetcarechile2025@gmail.com'
# DEFAULT_FROM_EMAIL = 'VetCare Chile <vetcarechile2025@gmail.com>'
