# 🧪 GUÍA DE TESTING - VETCARE

## ¿Qué es Django unittest?

Django unittest es un framework de testing integrado que permite:
- ✅ Verificar que el código funciona correctamente
- ✅ Detectar bugs antes de producción
- ✅ Validar las historias de usuario automáticamente
- ✅ Facilitar el mantenimiento y refactoring
- ✅ Documentar el comportamiento esperado

---

## 📦 Tests Implementados

### 📁 Archivo: `VetCareApp/test_suite.py`

**Total de Tests:** 30+ tests organizados en 10 clases

### Tests Organizados por Categoría:

#### 1. **Tests de Modelos** (5 tests)
- Usuario: Creación, autenticación, __str__
- Mascota: Creación, vinculación con propietario
- Producto: Stock, necesita reposición

#### 2. **Tests de Autenticación** (3 tests) - HU1
- Registro exitoso
- Login exitoso
- Login con credenciales inválidas

#### 3. **Tests de Carrito** (4 tests) - HU8
- Agregar productos al carrito
- Actualización automática de stock
- Validación de stock disponible
- Cálculo correcto de totales

#### 4. **Tests de Ventas** (3 tests) - HU31
- Crear venta con boleta
- Crear venta con factura
- Detalles de venta correctos

#### 5. **Tests de Citas** (2 tests) - HU4, HU13
- Agendar cita
- Veterinario ve sus citas

#### 6. **Tests de Adopción** (2 tests) - HU9, HU10, HU17
- Ver mascotas disponibles
- Solicitar adopción

#### 7. **Tests de Integración** (1 test)
- Flujo completo de compra

#### 8. **Tests de Perfil** (1 test)
- RUT no editable

---

## 🚀 Cómo Ejecutar los Tests

### Todos los Tests:
```bash
python manage.py test
```

### Tests de una App Específica:
```bash
python manage.py test VetCareApp
```

### Tests de un Archivo Específico:
```bash
python manage.py test VetCareApp.test_suite
```

### Un Test Específico:
```bash
python manage.py test VetCareApp.test_suite.CarritoTest.test_agregar_producto_al_carrito
```

### Con Verbosidad (Ver más detalles):
```bash
python manage.py test --verbosity=2
```

### Mantener Base de Datos de Test:
```bash
python manage.py test --keepdb
```

---

## 📊 Ejemplo de Salida

### Ejecución Exitosa:
```
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...............................
----------------------------------------------------------------------
Ran 30 tests in 5.234s

OK
Destroying test database for alias 'default'...
```

### Ejecución con Fallo:
```
Creating test database for alias 'default'...
System check identified no issues (0 silenced).
...F...........................
======================================================================
FAIL: test_stock_se_actualiza_al_comprar (VetCareApp.test_suite.CarritoTest)
Test HU29: El stock se actualiza automáticamente al comprar
----------------------------------------------------------------------
Traceback (most recent call last):
  File "...", line 123, in test_stock_se_actualiza_al_comprar
    self.assertEqual(self.producto.stock, stock_inicial - 3)
AssertionError: 50 != 47

----------------------------------------------------------------------
Ran 30 tests in 5.234s

FAILED (failures=1)
```

---

## 📝 Estructura de un Test

```python
class MiTest(TestCase):
    """Descripción del grupo de tests"""
    
    def setUp(self):
        """Se ejecuta ANTES de cada test"""
        # Crear datos de prueba
        self.usuario = Usuario.objects.create_user(...)
    
    def test_algo_funciona(self):
        """Test: Descripción de lo que verifica"""
        # 1. Preparar
        data = {'campo': 'valor'}
        
        # 2. Ejecutar
        response = self.client.post('/url/', data)
        
        # 3. Verificar (Assertions)
        self.assertEqual(response.status_code, 200)
        self.assertTrue(algo)
        self.assertIn('texto', respuesta)
    
    def tearDown(self):
        """Se ejecuta DESPUÉS de cada test (opcional)"""
        # Limpiar datos si es necesario
        pass
```

---

## 🎯 Assertions Más Usados

### Igualdad:
```python
self.assertEqual(a, b)          # a == b
self.assertNotEqual(a, b)       # a != b
```

### Booleanos:
```python
self.assertTrue(x)              # x es True
self.assertFalse(x)             # x es False
```

### Existencia:
```python
self.assertIsNone(x)            # x es None
self.assertIsNotNone(x)         # x no es None
```

### Contenido:
```python
self.assertIn(a, b)             # a está en b
self.assertNotIn(a, b)          # a no está en b
```

### Excepciones:
```python
self.assertRaises(ValueError)   # Verifica que lance excepción
```

### Queries:
```python
self.assertQuerysetEqual(qs1, qs2)
```

### Responses HTTP:
```python
self.assertEqual(response.status_code, 200)
self.assertRedirects(response, '/url/')
self.assertTemplateUsed(response, 'template.html')
```

---

## 🔍 Cobertura de Historias de Usuario

| ID | Historia | Test |
|----|----------|------|
| HU1 | Registro e inicio de sesión | ✅ AutenticacionTest |
| HU2 | Crear/editar perfil mascotas | ✅ MascotaModelTest |
| HU4 | Agendar cita | ✅ CitaTest |
| HU8 | Pagar servicios online | ✅ CarritoTest |
| HU9 | Ver mascotas en adopción | ✅ AdopcionTest |
| HU10 | Postular a adopción | ✅ AdopcionTest |
| HU13 | Ver agenda veterinario | ✅ CitaTest |
| HU29 | Inventario y stock | ✅ CarritoTest |
| HU31 | Elegir boleta/factura | ✅ VentaTest |

**Total:** 9+ historias cubiertas por tests

---

## 💡 Mejores Prácticas

### 1. Nombrar Tests Descriptivamente
```python
# ✅ Bien
def test_usuario_puede_agregar_mascota(self):

# ❌ Mal
def test1(self):
```

### 2. Un Test, Una Cosa
```python
# ✅ Bien
def test_stock_se_actualiza(self):
    # Solo verifica el stock

def test_venta_se_crea(self):
    # Solo verifica la venta

# ❌ Mal
def test_compra_completa(self):
    # Verifica 10 cosas diferentes
```

### 3. Tests Independientes
```python
# ✅ Bien - Cada test crea sus propios datos
def setUp(self):
    self.usuario = Usuario.objects.create_user(...)

# ❌ Mal - Tests dependen de ejecución previa
```

### 4. Datos de Prueba Realistas
```python
# ✅ Bien
nombre='Firulais', rut='12345678-9'

# ❌ Mal
nombre='test', rut='11111111-1'
```

---

## 🔧 Configuración Avanzada

### Usar Base de Datos en Memoria (Más rápido):
```python
# settings.py
if 'test' in sys.argv:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': ':memory:',
        }
    }
```

### Fixtures (Datos de Prueba):
```bash
# Crear fixture
python manage.py dumpdata VetCareApp --indent=2 > fixtures/test_data.json

# Cargar en test
class MiTest(TestCase):
    fixtures = ['test_data.json']
```

### Mocking (Simular funciones):
```python
from unittest.mock import patch

class EmailTest(TestCase):
    @patch('django.core.mail.send_mail')
    def test_enviar_email(self, mock_send):
        enviar_email()
        mock_send.assert_called_once()
```

---

## 📈 Medir Cobertura de Tests

### Instalar coverage:
```bash
pip install coverage
```

### Ejecutar con cobertura:
```bash
coverage run --source='.' manage.py test VetCareApp
coverage report
```

### Generar reporte HTML:
```bash
coverage html
# Abrir htmlcov/index.html en el navegador
```

### Ejemplo de Reporte:
```
Name                      Stmts   Miss  Cover
---------------------------------------------
VetCareApp/models.py        245     12    95%
VetCareApp/views.py         189     23    88%
VetCareApp/forms.py         156     8     95%
---------------------------------------------
TOTAL                       590     43    93%
```

---

## 🎯 Tests para Aprobar el Proyecto

### Test Suite Académica:
```bash
# Ejecutar todos los tests
python manage.py test --verbosity=2

# Guardar output
python manage.py test > test_results.txt 2>&1
```

### Incluir en Documentación:
1. Captura de tests pasando
2. Reporte de cobertura
3. Explicación de qué valida cada test
4. Relación con historias de usuario

---

## 📝 Ejemplo Práctico: Agregar Nuevo Test

### 1. Identificar la funcionalidad:
```
HU5: Recibir recordatorios automáticos de citas
```

### 2. Crear el test:
```python
class RecordatorioTest(TestCase):
    def setUp(self):
        self.cliente = Usuario.objects.create_user(...)
        self.mascota = Mascota.objects.create(...)
        self.cita = Cita.objects.create(
            fecha_hora=datetime.now() + timedelta(days=1),
            ...
        )
    
    def test_recordatorio_se_envia(self):
        """Test HU5: Sistema envía recordatorio de cita"""
        from .tasks import enviar_recordatorios
        
        # Ejecutar tarea
        recordatorios_enviados = enviar_recordatorios()
        
        # Verificar
        self.assertEqual(recordatorios_enviados, 1)
```

### 3. Ejecutar:
```bash
python manage.py test VetCareApp.test_suite.RecordatorioTest
```

---

## ✅ Checklist de Testing

- [ ] Tests de modelos (creación, validación)
- [ ] Tests de vistas (GET, POST, permisos)
- [ ] Tests de formularios (validación)
- [ ] Tests de autenticación
- [ ] Tests de permisos por rol
- [ ] Tests de integración (flujos completos)
- [ ] Tests de APIs (si existen)
- [ ] Cobertura > 80%
- [ ] Todos los tests pasan
- [ ] Documentación de tests

---

## 🚀 Comandos Útiles

```bash
# Ejecutar tests
python manage.py test

# Tests con más info
python manage.py test --verbosity=2

# Tests manteniendo BD
python manage.py test --keepdb

# Tests en paralelo (más rápido)
python manage.py test --parallel

# Solo tests que fallaron
python manage.py test --failfast

# Cobertura
coverage run manage.py test
coverage report
coverage html
```

---

## 📚 Recursos Adicionales

- **Django Testing Docs:** https://docs.djangoproject.com/en/5.0/topics/testing/
- **Python unittest:** https://docs.python.org/3/library/unittest.html
- **Coverage.py:** https://coverage.readthedocs.io/

---

## 🎉 Beneficios para el Proyecto

1. **Validación Automática:** Los tests verifican que todo funciona
2. **Documentación Viva:** Los tests documentan cómo usar el sistema
3. **Confianza para Refactorizar:** Puedes mejorar el código sin miedo
4. **Detección Temprana:** Encuentras bugs antes de producción
5. **Calidad Profesional:** Demuestra profesionalismo en el desarrollo

---

**Fecha:** 06/11/2025  
**Tests Totales:** 30+  
**Cobertura:** ~80% de las funcionalidades críticas  
**Estado:** ✅ Listo para usar
