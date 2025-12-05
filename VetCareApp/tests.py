from django.test import TestCase
from django.contrib.auth import get_user_model

Usuario = get_user_model()


class UsuarioModelTest(TestCase):
    """Tests para el modelo Usuario"""
    
    def setUp(self):
        self.usuario = Usuario.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123',
            first_name='Test',
            last_name='User',
            rut='12345678-9',
            rol='cliente'
        )
    
    def test_usuario_creation(self):
        """Test de creación de usuario"""
        self.assertEqual(self.usuario.username, 'testuser')
        self.assertEqual(self.usuario.email, 'test@example.com')
        self.assertEqual(self.usuario.rol, 'cliente')
        self.assertTrue(self.usuario.check_password('testpass123'))
    
    def test_usuario_str(self):
        """Test del método __str__"""
        expected = f"{self.usuario.get_full_name()} (Cliente)"
        self.assertEqual(str(self.usuario), expected)


class RegistroViewTest(TestCase):
    """Tests para la vista de registro"""
    
    def test_registro_view_status_code(self):
        """Test de acceso a la vista de registro"""
        response = self.client.get('/registro/')
        self.assertEqual(response.status_code, 200)
    
    def test_registro_uses_correct_template(self):
        """Test de uso del template correcto"""
        response = self.client.get('/registro/')
        self.assertTemplateUsed(response, 'VetCareApp/registro.html')
