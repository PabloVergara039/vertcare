"""
Suite de Tests Completa para VetCare
Cubre las 21 historias de usuario principales y funcionalidades críticas
Ejecutar con: python manage.py test
"""
from django.test import TestCase, Client
from django.urls import reverse
from django.contrib.auth import get_user_model
from decimal import Decimal
from datetime import date, datetime, timedelta
from .models import (
    Usuario, Mascota, ProductoInventario, Cita, 
    Carrito, CarritoItem, Venta, DetalleVenta,
    MascotaAdopcion, SolicitudAdopcion
)

Usuario = get_user_model()


# ==================== TESTS DE MODELOS ====================

class UsuarioModelTest(TestCase):
    """Tests para el modelo de Usuario"""
    
    def setUp(self):
        """Configuración inicial antes de cada test"""
        self.usuario = Usuario.objects.create_user(
            username='12345678-9',
            rut='12345678-9',
            first_name='Juan',
            last_name='Pérez',
            email='juan@test.com',
            password='testpass123',
            rol='cliente'
        )
    
    def test_usuario_creado_correctamente(self):
        """Test: El usuario se crea con todos sus atributos"""
        self.assertEqual(self.usuario.rut, '12345678-9')
        self.assertEqual(self.usuario.email, 'juan@test.com')
        self.assertEqual(self.usuario.rol, 'cliente')
        self.assertTrue(self.usuario.is_active)
    
    def test_usuario_str_method(self):
        """Test: El método __str__ devuelve el formato correcto"""
        expected = "Juan Pérez (Cliente)"
        self.assertEqual(str(self.usuario), expected)
    
    def test_usuario_puede_autenticarse(self):
        """Test: El usuario puede hacer login"""
        client = Client()
        login_successful = client.login(username='12345678-9', password='testpass123')
        self.assertTrue(login_successful)


class MascotaModelTest(TestCase):
    """Tests para el modelo de Mascota - HU2"""
    
    def setUp(self):
        self.cliente = Usuario.objects.create_user(
            username='11111111-1',
            rut='11111111-1',
            first_name='María',
            last_name='González',
            email='maria@test.com',
            password='testpass123',
            rol='cliente'
        )
        
        self.mascota = Mascota.objects.create(
            propietario=self.cliente,
            nombre='Firulais',
            especie='perro',
            raza='Labrador',
            sexo='macho',
            fecha_nacimiento=date(2020, 1, 1),
            color='Dorado',
            peso=Decimal('25.5'),
            activo=True
        )
    
    def test_mascota_creada_correctamente(self):
        """Test: La mascota se crea con todos sus atributos"""
        self.assertEqual(self.mascota.nombre, 'Firulais')
        self.assertEqual(self.mascota.especie, 'perro')
        self.assertEqual(self.mascota.propietario, self.cliente)
        self.assertTrue(self.mascota.activo)
    
    def test_mascota_pertenece_al_cliente(self):
        """Test HU2: El cliente puede registrar su mascota"""
        mascotas_del_cliente = Mascota.objects.filter(propietario=self.cliente)
        self.assertEqual(mascotas_del_cliente.count(), 1)
        self.assertEqual(mascotas_del_cliente.first(), self.mascota)
    
    def test_mascota_se_mantiene_activa(self):
        """Test: Las mascotas se guardan como activas por defecto"""
        nueva_mascota = Mascota.objects.create(
            propietario=self.cliente,
            nombre='Max',
            especie='perro',
            raza='Pastor Alemán',
            sexo='macho',
            fecha_nacimiento=date(2021, 6, 15),
            color='Negro',
            peso=Decimal('30.0')
        )
        self.assertTrue(nueva_mascota.activo)


class ProductoInventarioTest(TestCase):
    """Tests para productos - HU29"""
    
    def setUp(self):
        self.producto = ProductoInventario.objects.create(
            codigo='MED001',
            nombre='Antipulgas',
            descripcion='Tratamiento antipulgas',
            categoria='medicamento',
            precio_compra=Decimal('5000'),
            precio_venta=Decimal('10000'),
            stock=30,
            stock_minimo=5,
            activo=True
        )
    
    def test_producto_necesita_reposicion(self):
        """Test HU29: Sistema detecta cuando necesita reposición"""
        self.producto.stock = 3
        self.producto.save()
        self.assertTrue(self.producto.necesita_reposicion)
    
    def test_producto_no_necesita_reposicion(self):
        """Test: Producto con stock suficiente"""
        self.assertFalse(self.producto.necesita_reposicion)


# ==================== TESTS DE AUTENTICACIÓN ====================

class AutenticacionTest(TestCase):
    """Tests para autenticación y registro - HU1"""
    
    def setUp(self):
        self.client = Client()
        self.registro_url = reverse('registro')
        self.login_url = reverse('login')
    
    def test_registro_usuario_exitoso(self):
        """Test HU1: Usuario puede registrarse"""
        response = self.client.post(self.registro_url, {
            'username': '99999999-9',
            'rut': '99999999-9',
            'first_name': 'Nuevo',
            'last_name': 'Usuario',
            'email': 'nuevo@test.com',
            'password1': 'TestPass123!',
            'password2': 'TestPass123!',
            'rol': 'cliente',
            'telefono': '912345678'
        })
        
        # Verificar que el usuario se creó
        self.assertTrue(Usuario.objects.filter(rut='99999999-9').exists())
    
    def test_login_exitoso(self):
        """Test HU1: Usuario puede iniciar sesión"""
        # Crear usuario primero
        Usuario.objects.create_user(
            username='88888888-8',
            rut='88888888-8',
            password='testpass123',
            email='test@test.com',
            rol='cliente'
        )
        
        # Intentar login
        response = self.client.post(self.login_url, {
            'username': '88888888-8',
            'password': 'testpass123'
        })
        
        # Verificar que redirige (login exitoso)
        self.assertEqual(response.status_code, 302)
    
    def test_login_rut_invalido(self):
        """Test: Login falla con RUT incorrecto"""
        Usuario.objects.create_user(
            username='77777777-7',
            rut='77777777-7',
            password='testpass123',
            email='fail@test.com',
            rol='cliente'
        )
        
        response = self.client.post(self.login_url, {
            'username': '77777777-7',
            'password': 'wrong_password'
        })
        
        # No debería estar autenticado
        self.assertFalse(response.wsgi_request.user.is_authenticated)


# ==================== TESTS DE CARRITO DE COMPRAS ====================

class CarritoTest(TestCase):
    """Tests para el carrito de compras - HU8"""
    
    def setUp(self):
        self.client = Client()
        self.usuario = Usuario.objects.create_user(
            username='77777777-7',
            rut='77777777-7',
            password='testpass123',
            email='carrito@test.com',
            rol='cliente'
        )
        self.client.login(username='77777777-7', password='testpass123')
        
        self.producto = ProductoInventario.objects.create(
            codigo='PROD001',
            nombre='Alimento Premium',
            descripcion='Alimento para perros',
            categoria='alimento',
            precio_compra=Decimal('8000'),
            precio_venta=Decimal('15000'),
            stock=50,
            activo=True
        )
    
    def test_agregar_producto_al_carrito(self):
        """Test HU8: Cliente puede agregar productos al carrito"""
        response = self.client.post(
            reverse('agregar_al_carrito', args=[self.producto.id]),
            {'cantidad': 2}
        )
        
        # Verificar que se creó el carrito
        carrito = Carrito.objects.filter(usuario=self.usuario).first()
        self.assertIsNotNone(carrito)
        
        # Verificar que el producto está en el carrito
        item = CarritoItem.objects.filter(carrito=carrito, producto=self.producto).first()
        self.assertIsNotNone(item)
        self.assertEqual(item.cantidad, 2)
    
    def test_stock_se_actualiza_al_comprar(self):
        """Test HU29: El stock se actualiza automáticamente al comprar"""
        # Agregar al carrito
        carrito, _ = Carrito.objects.get_or_create(usuario=self.usuario)
        CarritoItem.objects.create(
            carrito=carrito,
            producto=self.producto,
            cantidad=3
        )
        
        stock_inicial = self.producto.stock
        
        # Procesar compra
        response = self.client.post(
            reverse('procesar_compra'),
            {
                'tipo_documento': 'boleta',
                'metodo_pago': 'transferencia'
            }
        )
        
        # Verificar que el stock se redujo
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, stock_inicial - 3)
    
    def test_no_permite_comprar_mas_del_stock(self):
        """Test: No se puede agregar más cantidad del stock disponible"""
        response = self.client.post(
            reverse('agregar_al_carrito', args=[self.producto.id]),
            {'cantidad': 100}  # Más del stock disponible (50)
        )
        
        # Debería mostrar error
        messages = list(response.wsgi_request._messages)
        self.assertTrue(any('disponibles' in str(m) for m in messages))
    
    def test_carrito_muestra_total_correcto(self):
        """Test: El carrito calcula el total correctamente"""
        carrito, _ = Carrito.objects.get_or_create(usuario=self.usuario)
        CarritoItem.objects.create(
            carrito=carrito,
            producto=self.producto,
            cantidad=2
        )
        
        total_esperado = self.producto.precio_venta * 2
        total_carrito = sum(item.get_subtotal() for item in carrito.items.all())
        
        self.assertEqual(total_carrito, total_esperado)


# ==================== TESTS DE VENTAS Y FACTURACIÓN ====================

class VentaTest(TestCase):
    """Tests para ventas y facturación - HU31"""
    
    def setUp(self):
        self.cliente = Usuario.objects.create_user(
            username='22222222-2',
            rut='22222222-2',
            password='testpass123',
            email='venta@test.com',
            rol='cliente',
            first_name='Carlos',
            last_name='Martínez'
        )
        
        self.producto = ProductoInventario.objects.create(
            codigo='VENTA001',
            nombre='Collar',
            descripcion='Collar para perros',
            categoria='accesorio',
            precio_compra=Decimal('3000'),
            precio_venta=Decimal('7000'),
            stock=20,
            activo=True
        )
    
    def test_crear_venta_con_boleta(self):
        """Test HU31: Cliente puede elegir boleta"""
        venta = Venta.objects.create(
            numero_documento='BOL-20251106-0001',
            tipo_documento='boleta',
            cliente=self.cliente,
            subtotal=Decimal('7000'),
            iva=Decimal('1330'),
            total=Decimal('8330'),
            metodo_pago='efectivo',
            vendedor=self.cliente
        )
        
        self.assertEqual(venta.tipo_documento, 'boleta')
        self.assertEqual(venta.cliente, self.cliente)
    
    def test_crear_venta_con_factura(self):
        """Test HU31: Cliente puede elegir factura"""
        venta = Venta.objects.create(
            numero_documento='FAC-20251106-0001',
            tipo_documento='factura',
            cliente=self.cliente,
            subtotal=Decimal('7000'),
            iva=Decimal('1330'),
            total=Decimal('8330'),
            metodo_pago='transferencia',
            vendedor=self.cliente
        )
        
        self.assertEqual(venta.tipo_documento, 'factura')
    
    def test_detalle_venta_correcto(self):
        """Test: El detalle de venta se registra correctamente"""
        venta = Venta.objects.create(
            numero_documento='BOL-20251106-0002',
            tipo_documento='boleta',
            cliente=self.cliente,
            subtotal=Decimal('7000'),
            iva=Decimal('1330'),
            total=Decimal('8330'),
            metodo_pago='tarjeta',
            vendedor=self.cliente
        )
        
        detalle = DetalleVenta.objects.create(
            venta=venta,
            producto=self.producto,
            descripcion=self.producto.nombre,
            cantidad=1,
            precio_unitario=self.producto.precio_venta,
            subtotal=Decimal('7000')
        )
        
        self.assertEqual(detalle.venta, venta)
        self.assertEqual(detalle.cantidad, 1)


# ==================== TESTS DE CITAS ====================

class CitaTest(TestCase):
    """Tests para el sistema de citas - HU4"""
    
    def setUp(self):
        self.cliente = Usuario.objects.create_user(
            username='66666666-6',
            rut='66666666-6',
            password='testpass123',
            email='cita@test.com',
            rol='cliente'
        )
        
        self.veterinario = Usuario.objects.create_user(
            username='55555555-5',
            rut='55555555-5',
            password='testpass123',
            email='vet@test.com',
            rol='veterinario'
        )
        
        self.mascota = Mascota.objects.create(
            propietario=self.cliente,
            nombre='Max',
            especie='perro',
            raza='Golden',
            sexo='macho',
            fecha_nacimiento=date(2019, 5, 10),
            color='Dorado',
            peso=Decimal('30.0')
        )
    
    def test_crear_cita(self):
        """Test HU4: Cliente puede agendar una cita"""
        fecha_cita = datetime.now() + timedelta(days=3)
        
        cita = Cita.objects.create(
            mascota=self.mascota,
            veterinario=self.veterinario,
            fecha_hora=fecha_cita,
            motivo='Consulta general',
            estado='pendiente'
        )
        
        self.assertEqual(cita.mascota, self.mascota)
        self.assertEqual(cita.veterinario, self.veterinario)
        self.assertEqual(cita.estado, 'pendiente')
    
    def test_cita_asignada_al_veterinario(self):
        """Test HU13: Veterinario puede ver sus citas"""
        fecha_cita = datetime.now() + timedelta(days=1)
        
        cita = Cita.objects.create(
            mascota=self.mascota,
            veterinario=self.veterinario,
            fecha_hora=fecha_cita,
            motivo='Vacunación',
            estado='confirmada'
        )
        
        citas_veterinario = Cita.objects.filter(veterinario=self.veterinario)
        self.assertEqual(citas_veterinario.count(), 1)


# ==================== TESTS DE ADOPCIÓN ====================

class AdopcionTest(TestCase):
    """Tests para el sistema de adopciones - HU9, HU10, HU17"""
    
    def setUp(self):
        self.cliente = Usuario.objects.create_user(
            username='44444444-4',
            rut='44444444-4',
            password='testpass123',
            email='adopcion@test.com',
            rol='cliente'
        )
        
        self.veterinario = Usuario.objects.create_user(
            username='33333333-3',
            rut='33333333-3',
            password='testpass123',
            email='vetadop@test.com',
            rol='veterinario'
        )
        
        self.mascota_adopcion = MascotaAdopcion.objects.create(
            nombre='Luna',
            especie='gato',
            raza='Persa',
            edad_aproximada=24,  # Edad en meses (2 años)
            sexo='hembra',
            tamano='mediano',
            color='Blanco',
            peso=Decimal('4.5'),
            descripcion='Gata cariñosa',
            caracter='Tranquila y sociable',
            estado='disponible',
            veterinario_encargado=self.veterinario
        )
    
    def test_ver_mascotas_en_adopcion(self):
        """Test HU9: Cliente puede ver mascotas disponibles"""
        mascotas = MascotaAdopcion.objects.filter(estado='disponible')
        self.assertEqual(mascotas.count(), 1)
        self.assertEqual(mascotas.first().nombre, 'Luna')
    
    def test_solicitar_adopcion(self):
        """Test HU10: Cliente puede postular a adopción"""
        solicitud = SolicitudAdopcion.objects.create(
            mascota=self.mascota_adopcion,
            solicitante=self.cliente,
            edad=30,
            ocupacion='Ingeniero',
            telefono_contacto='+56912345678',
            email_contacto='test@adopcion.com',
            tipo_vivienda='casa',
            tipo_propiedad='propia',
            tiene_patio=True,
            tamano_vivienda='100m²',
            direccion_completa='Calle Test 123',
            tiene_mascotas_actuales=False,
            experiencia_previa='He tenido perros',
            cantidad_adultos=2,
            cantidad_ninos=0,
            todos_estan_acuerdo=True,
            quien_cuidara='Yo y mi pareja',
            compromiso_cuidados='Nos comprometemos',
            plan_vacaciones='Llevamos con nosotros',
            motivo_adopcion='Queremos un compañero',
            conoce_responsabilidades=True,
            referencia_nombre='Juan Pérez',
            referencia_telefono='+56987654321',
            referencia_relacion='Amigo',
            estado='pendiente'
        )
        
        self.assertEqual(solicitud.mascota, self.mascota_adopcion)
        self.assertEqual(solicitud.solicitante, self.cliente)
        self.assertEqual(solicitud.estado, 'pendiente')


# ==================== TESTS DE INTEGRACIÓN ====================

class IntegracionCompletaTest(TestCase):
    """Tests de integración del flujo completo de compra"""
    
    def setUp(self):
        self.client = Client()
        self.usuario = Usuario.objects.create_user(
            username='10000000-0',
            rut='10000000-0',
            password='testpass123',
            email='integracion@test.com',
            rol='cliente',
            first_name='Test',
            last_name='Usuario'
        )
        self.client.login(username='10000000-0', password='testpass123')
        
        self.producto = ProductoInventario.objects.create(
            codigo='INT001',
            nombre='Shampoo',
            descripcion='Shampoo para perros',
            categoria='higiene',
            precio_compra=Decimal('5000'),
            precio_venta=Decimal('12000'),
            stock=100,
            activo=True
        )
    
    def test_flujo_completo_de_compra(self):
        """Test: Flujo completo de compra"""
        # 1. Agregar al carrito
        response = self.client.post(
            reverse('agregar_al_carrito', args=[self.producto.id]),
            {'cantidad': 2}
        )
        self.assertEqual(response.status_code, 302)
        
        # 2. Verificar que está en el carrito
        carrito = Carrito.objects.get(usuario=self.usuario)
        self.assertEqual(carrito.items.count(), 1)
        
        # 3. Procesar compra
        response = self.client.post(
            reverse('procesar_compra'),
            {
                'tipo_documento': 'boleta',
                'metodo_pago': 'tarjeta'
            }
        )
        
        # 4. Verificar que se creó la venta
        venta = Venta.objects.filter(cliente=self.usuario).first()
        self.assertIsNotNone(venta)
        
        # 5. Verificar stock actualizado
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 98)


# ==================== TESTS DE PERFIL ====================

class PerfilTest(TestCase):
    """Tests para el perfil de usuario"""
    
    def setUp(self):
        self.client = Client()
        self.usuario = Usuario.objects.create_user(
            username='20000000-0',
            rut='20000000-0',
            password='testpass123',
            email='perfil@test.com',
            rol='cliente',
            first_name='Pedro',
            last_name='López'
        )
        self.client.login(username='20000000-0', password='testpass123')
    
    def test_rut_no_editable(self):
        """Test: El RUT no se puede editar"""
        from .forms import EditarPerfilForm
        form = EditarPerfilForm()
        self.assertNotIn('rut', form.fields)


# ==================== TESTS DE REGRESIÓN ====================

class ProductoRegressionTest(TestCase):
    """
    Pruebas de Regresión para la funcionalidad de Productos.
    Verifica que la lógica del modelo y las vistas CRUD funcionen correctamente.
    """
    
    def setUp(self):
        """Configuración inicial para cada test"""
        self.veterinario = Usuario.objects.create_user(
            username='30000000-0',
            rut='30000000-0',
            password='testpass123',
            email='vetregresion@test.com',
            rol='veterinario'
        )
        self.client = Client()
        self.client.login(username='30000000-0', password='testpass123')
    
    # --- 1. Regresión en la Lógica del Modelo ---
    
    def test_modelo_producto_creacion(self):
        """Verifica que el modelo ProductoInventario se crea y guarda correctamente"""
        producto = ProductoInventario.objects.create(
            codigo='REG001',
            nombre='Laptop Gaming',
            descripcion='Laptop para gaming de alta gama',
            categoria='accesorio',
            precio_compra=Decimal('1000.00'),
            precio_venta=Decimal('1500.50'),
            stock=10,
            activo=True
        )
        
        # Afirmación 1: El objeto se creó y se le asignó un ID
        self.assertIsInstance(producto, ProductoInventario)
        self.assertIsNotNone(producto.id)
        self.assertEqual(ProductoInventario.objects.count(), 1)
        
        # Afirmación 2: Los valores se guardaron correctamente
        self.assertEqual(producto.nombre, 'Laptop Gaming')
        self.assertEqual(producto.precio_venta, Decimal('1500.50'))
        self.assertEqual(producto.stock, 10)
    
    def test_propiedad_necesita_reposicion(self):
        """Verifica que la propiedad necesita_reposicion funcione en varios escenarios"""
        
        # Caso A: No necesita reposición (Stock > stock_minimo)
        p_suficiente = ProductoInventario.objects.create(
            codigo='REG002',
            nombre='Producto A',
            descripcion='Descripción A',
            categoria='alimento',
            precio_compra=Decimal('5.00'),
            precio_venta=Decimal('10.00'),
            stock=20,
            stock_minimo=5
        )
        self.assertFalse(p_suficiente.necesita_reposicion)
        
        # Caso B: Necesita reposición (Stock < stock_minimo)
        p_bajo_stock = ProductoInventario.objects.create(
            codigo='REG003',
            nombre='Producto B',
            descripcion='Descripción B',
            categoria='medicamento',
            precio_compra=Decimal('3.00'),
            precio_venta=Decimal('5.00'),
            stock=2,
            stock_minimo=10
        )
        self.assertTrue(p_bajo_stock.necesita_reposicion)
        
        # Caso C: Stock exactamente en el mínimo (también necesita reposición)
        p_en_minimo = ProductoInventario.objects.create(
            codigo='REG004',
            nombre='Producto C',
            descripcion='Descripción C',
            categoria='higiene',
            precio_compra=Decimal('4.00'),
            precio_venta=Decimal('8.00'),
            stock=5,
            stock_minimo=5
        )
        # Con stock <= stock_minimo, debe retornar True
        self.assertTrue(p_en_minimo.necesita_reposicion)
    
    def test_producto_activo_inactivo(self):
        """Verifica el comportamiento del campo activo"""
        
        # Producto activo
        p_activo = ProductoInventario.objects.create(
            codigo='REG005',
            nombre='Producto Activo',
            descripcion='Descripción',
            categoria='juguete',
            precio_compra=Decimal('5.00'),
            precio_venta=Decimal('10.00'),
            stock=10,
            activo=True
        )
        self.assertTrue(p_activo.activo)
        
        # Cambiar a inactivo
        p_activo.activo = False
        p_activo.save()
        p_activo.refresh_from_db()
        self.assertFalse(p_activo.activo)
    
    # --- 2. Regresión en las Vistas (CRUD) ---
    
    def test_lista_productos_vista(self):
        """Verifica que la vista de gestión de productos carga correctamente"""
        
        # Preparación: Creamos un producto para que la lista no esté vacía
        ProductoInventario.objects.create(
            codigo='REG006',
            nombre='Test Regresión Vista',
            descripcion='Producto de prueba',
            categoria='medicamento',
            precio_compra=Decimal('50.00'),
            precio_venta=Decimal('99.99'),
            stock=5,
            activo=True
        )
        
        # Simulación: Solicitud GET a la URL de gestión
        url = reverse('gestionar_productos')
        response = self.client.get(url)
        
        # Afirmación 1: Código de estado 200 (OK)
        self.assertEqual(response.status_code, 200)
        
        # Afirmación 2: El producto de prueba se muestra en el contenido
        self.assertContains(response, 'Test Regresión Vista')
        
        # Afirmación 3: La vista utiliza la plantilla correcta
        self.assertTemplateUsed(response, 'VetCareApp/productos/gestionar.html')
    
    def test_agregar_producto_vista(self):
        """Verifica que se puede agregar un producto desde la vista"""
        
        url = reverse('agregar_producto')
        
        # Datos del formulario
        data = {
            'codigo': 'REG007',
            'nombre': 'Nuevo Producto Test',
            'descripcion': 'Descripción del producto de prueba',
            'categoria': 'alimento',
            'precio_compra': '10.00',
            'precio_venta': '20.00',
            'stock': 50,
            'stock_minimo': 10,
            'activo': True
        }
        
        # Enviar POST
        response = self.client.post(url, data)
        
        # Verificar que se creó el producto
        self.assertTrue(ProductoInventario.objects.filter(codigo='REG007').exists())
        producto = ProductoInventario.objects.get(codigo='REG007')
        self.assertEqual(producto.nombre, 'Nuevo Producto Test')
    
    def test_eliminar_producto_toggle_activo(self):
        """Verifica que eliminar producto cambia el estado activo"""
        
        # Crear producto activo
        producto = ProductoInventario.objects.create(
            codigo='REG008',
            nombre='Producto a Eliminar',
            descripcion='Test',
            categoria='otro',
            precio_compra=Decimal('5.00'),
            precio_venta=Decimal('10.00'),
            stock=5,
            activo=True
        )
        
        # Simular eliminación (toggle activo)
        url = reverse('eliminar_producto', args=[producto.id])
        response = self.client.post(url)
        
        # Verificar que cambió a inactivo
        producto.refresh_from_db()
        self.assertFalse(producto.activo)
        
        # Reactivar
        response = self.client.post(url)
        producto.refresh_from_db()
        self.assertTrue(producto.activo)


# ==================== TESTS DE HUMO (SMOKE TESTS) ====================

class SmokeTest(TestCase):
    """
    Pruebas de Humo: verifica la estabilidad básica del sistema.
    Debe ser rápida y solo cubrir funcionalidades críticas.
    """
    
    @classmethod
    def setUpTestData(cls):
        """Preparación de datos para todos los tests de humo"""
        
        # 1. Crear usuario cliente de prueba
        cls.test_cliente = Usuario.objects.create_user(
            username='40000000-0',
            rut='40000000-0',
            password='PasswordSeguro123',
            email='smoke_cliente@test.com',
            rol='cliente',
            first_name='Usuario',
            last_name='Smoke Test'
        )
        
        # 2. Crear usuario veterinario de prueba
        cls.test_veterinario = Usuario.objects.create_user(
            username='50000000-0',
            rut='50000000-0',
            password='VetPass123',
            email='smoke_vet@test.com',
            rol='veterinario',
            first_name='Doctor',
            last_name='Veterinario'
        )
    
    # --- 1. Verificación de Carga de la Página Principal ---
    
    def test_home_page_loads(self):
        """Verifica que la página principal (home) carga o redirige correctamente"""
        
        # Obtener la URL de home
        url = reverse('home')
        
        # Simular solicitud GET
        response = self.client.get(url)
        
        # Afirmación: Debe ser 200 (OK) o 302 (redirect a login si requiere auth)
        self.assertIn(response.status_code, [200, 302])
        
        # Si redirige, debe ser al login
        if response.status_code == 302:
            self.assertTrue(response.url.startswith('/login') or '/accounts/login' in response.url)
    
    # --- 2. Verificación de Funcionalidad Crítica (Inicio de Sesión) ---
    
    def test_successful_login_cliente(self):
        """Verifica que un cliente pueda iniciar sesión correctamente"""
        
        # Intentar iniciar sesión con credenciales válidas
        login_successful = self.client.login(
            username='40000000-0',
            password='PasswordSeguro123'
        )
        
        # Afirmación: La llamada a client.login() debe retornar True
        self.assertTrue(login_successful)
        
        # Verificar que se puede acceder a una página que requiere autenticación
        response = self.client.get(reverse('mi_perfil'))
        self.assertEqual(response.status_code, 200)
    
    def test_successful_login_veterinario(self):
        """Verifica que un veterinario pueda iniciar sesión correctamente"""
        
        login_successful = self.client.login(
            username='50000000-0',
            password='VetPass123'
        )
        
        self.assertTrue(login_successful)
        
        # Verificar acceso al dashboard de veterinario
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
    
    def test_login_failed_wrong_password(self):
        """Verifica que el login falla con contraseña incorrecta"""
        
        login_failed = self.client.login(
            username='40000000-0',
            password='ContraseñaIncorrecta'
        )
        
        # Afirmación: Debe retornar False
        self.assertFalse(login_failed)
    
    # --- 3. Verificación de URLs Críticas ---
    
    def test_registro_page_loads(self):
        """Verifica que la página de registro carga correctamente"""
        
        url = reverse('registro')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Registro")
    
    def test_login_page_loads(self):
        """Verifica que la página de login carga correctamente"""
        
        url = reverse('login')
        response = self.client.get(url)
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'VetCareApp/login.html')
    
    def test_tienda_loads_without_auth(self):
        """Verifica que la tienda carga o redirige correctamente"""
        
        url = reverse('tienda')
        response = self.client.get(url)
        
        # La tienda puede requerir autenticación (302) o ser pública (200)
        self.assertIn(response.status_code, [200, 302])
    
    # --- 4. Verificación de URL No Existente ---
    
    def test_page_not_found(self):
        """Verifica que una URL inexistente retorna el código 404"""
        
        # Solicitud a una URL que no existe
        response = self.client.get('/una-pagina-que-definitivamente-no-existe/')
        
        # Afirmación: El código de estado HTTP debe ser 404 (Not Found)
        self.assertEqual(response.status_code, 404)
    
    # --- 5. Verificación de Redirección para Páginas Protegidas ---
    
    def test_protected_page_redirects_when_not_authenticated(self):
        """Verifica que páginas protegidas redirigen al login si no estás autenticado"""
        
        # Intentar acceder a "mis citas" sin estar autenticado
        url = reverse('mis_citas')
        response = self.client.get(url)
        
        # Debe redirigir al login (código 302)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(response.url.startswith('/login'))
    
    # --- 6. Verificación de Funcionalidad de Adopción ---
    
    def test_lista_adopciones_loads(self):
        """Verifica que la lista de adopciones carga o redirige correctamente"""
        
        url = reverse('lista_adopciones')
        response = self.client.get(url)
        
        # Puede requerir autenticación (302) o ser pública (200)
        self.assertIn(response.status_code, [200, 302])
    
    # --- 7. Verificación de Base de Datos Funcional ---
    
    def test_database_operations(self):
        """Verifica operaciones básicas de base de datos"""
        
        # Contar usuarios iniciales
        initial_count = Usuario.objects.count()
        
        # Crear nuevo usuario
        Usuario.objects.create_user(
            username='60000000-0',
            rut='60000000-0',
            password='TestDB123',
            email='dbtest@test.com',
            rol='cliente'
        )
        
        # Verificar que aumentó el conteo
        self.assertEqual(Usuario.objects.count(), initial_count + 1)
        
        # Verificar que se puede recuperar
        user = Usuario.objects.get(rut='60000000-0')
        self.assertEqual(user.email, 'dbtest@test.com')

