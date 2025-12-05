import ssl
from django.core.mail.backends.smtp import EmailBackend

class CustomEmailBackend(EmailBackend):
    """
    Backend personalizado que ignora la verificación estricta de SSL.
    Soluciona el error: [SSL: CERTIFICATE_VERIFY_FAILED]
    """
    def _get_ssl_context(self):
        if self.ssl_context is None:
            self.ssl_context = ssl.create_default_context()
            self.ssl_context.check_hostname = False
            self.ssl_context.verify_mode = ssl.CERT_NONE
        return self.ssl_context
