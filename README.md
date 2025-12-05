# VetCare - Sistema de Gestión Veterinaria

Sistema completo de gestión veterinaria desarrollado con Django, diseñado para administrar clientes, mascotas, citas, historiales médicos, vacunas, inventario y ventas.

## 🚀 Características

- ✅ Sistema de autenticación con roles (Cliente, Veterinario, Admin)
- ✅ Registro de clientes con validación de RUT chileno
- ✅ Gestión completa de mascotas
- ✅ Sistema de citas veterinarias
- ✅ Historial médico detallado
- ✅ Control de vacunas
- ✅ Inventario de productos
- ✅ Sistema de ventas con boletas/facturas
- ✅ Dashboard interactivo
- ✅ Diseño responsive con Bootstrap 5
- ✅ Interfaz moderna y profesional

## 📋 Requisitos Previos

- Python 3.8 o superior
- XAMPP (para MySQL)
- pip (gestor de paquetes de Python)

## 🔧 Instalación

### 1. Preparar la Base de Datos

1. Inicia XAMPP y activa el servicio MySQL
2. Abre phpMyAdmin (http://localhost/phpmyadmin)
3. Crea una nueva base de datos:
   - Nombre: `vetcare_db`
   - Cotejamiento: `utf8mb4_general_ci`

### 2. Configurar el Proyecto

```bash
# Navegar a la carpeta del proyecto
cd VetCare

# Crear un entorno virtual (recomendado)
python -m venv venv

# Activar el entorno virtual
# En Windows:
venv\Scripts\activate
# En Linux/Mac:
source venv/bin/activate

# Instalar las dependencias
pip install -r requirements.txt
```

### 3. Configurar Django

```bash
# Crear las migraciones
python manage.py makemigrations

# Aplicar las migraciones a la base de datos
python manage.py migrate

# Crear un superusuario para el panel de administración
python manage.py createsuperuser
# Te pedirá:
# - Username (ejemplo: admin)
# - Email (ejemplo: admin@vetcare.com)
# - Password (mínimo 8 caracteres)
# - RUT (formato: 12345678-9)
```

### 4. Ejecutar el Servidor

```bash
# Iniciar el servidor de desarrollo
python manage.py runserver

# El servidor estará disponible en: http://127.0.0.1:8000/
```

## 🌐 Acceso al Sistema

### URLs Principales

- **Página de inicio**: http://127.0.0.1:8000/
- **Registro de clientes**: http://127.0.0.1:8000/registro/
- **Inicio de sesión**: http://127.0.0.1:8000/login/
- **Dashboard**: http://127.0.0.1:8000/home/
- **Panel de administración**: http://127.0.0.1:8000/admin/

### Credenciales de Prueba

Después de ejecutar `createsuperuser`, usa esas credenciales para:
- Acceder al panel de administración (`/admin/`)
- Iniciar sesión en el sistema

Para crear un cliente de prueba:
1. Ve a http://127.0.0.1:8000/registro/
2. Completa el formulario de registro
3. Automáticamente iniciará sesión como cliente

## 📁 Estructura del Proyecto

```
VetCare/
│
├── VetCare/                    # Configuración del proyecto
│   ├── __init__.py
│   ├── settings.py             # Configuración principal
│   ├── urls.py                 # URLs principales
│   ├── asgi.py
│   └── wsgi.py
│
├── VetCareApp/                 # Aplicación principal
│   ├── migrations/             # Migraciones de base de datos
│   ├── __init__.py
│   ├── admin.py                # Configuración del admin
│   ├── apps.py
│   ├── models.py               # Modelos de datos
│   ├── views.py                # Vistas
│   ├── forms.py                # Formularios
│   ├── urls.py                 # URLs de la app
│   └── tests.py                # Tests
│
├── templates/                  # Templates HTML
│   └── VetCareApp/
│       ├── base.html           # Template base
│       ├── index.html          # Página de inicio
│       ├── registro.html       # Registro
│       ├── login.html          # Login
│       └── home.html           # Dashboard
│
├── static/                     # Archivos estáticos
│   ├── css/
│   │   └── style.css           # Estilos personalizados
│   └── js/
│       └── main.js             # JavaScript principal
│
├── media/                      # Archivos subidos por usuarios
├── manage.py                   # Comando de Django
├── requirements.txt            # Dependencias
└── .gitignore
```

## 🎨 Modelos Implementados

### Usuario
- Sistema de autenticación personalizado
- Roles: Cliente, Veterinario, Administrador
- Información personal completa

### Mascota
- Registro completo de mascotas
- Especies, razas, datos médicos
- Relación con propietarios

### Servicio
- Catálogo de servicios veterinarios
- Categorías y precios
- Duración estimada

### Cita
- Gestión de citas veterinarias
- Estados: Pendiente, Confirmada, Completada, etc.
- Asignación de veterinarios

### HistorialMedico
- Registro detallado de consultas
- Diagnósticos y tratamientos
- Archivos adjuntos

### Vacuna
- Control de vacunación
- Programación de dosis
- Lotes y laboratorios

### ProductoInventario
- Gestión de inventario
- Control de stock
- Alertas de reposición

### Venta y DetalleVenta
- Sistema de ventas completo
- Boletas y facturas
- Métodos de pago

## 🛠️ Comandos Útiles

```bash
# Crear nuevas migraciones después de cambios en models.py
python manage.py makemigrations

# Aplicar migraciones
python manage.py migrate

# Crear superusuario
python manage.py createsuperuser

# Ejecutar tests
python manage.py test

# Recopilar archivos estáticos (para producción)
python manage.py collectstatic

# Acceder al shell de Django
python manage.py shell

# Ver todas las migraciones
python manage.py showmigrations

# Revertir migraciones
python manage.py migrate VetCareApp zero
```

## 🐛 Solución de Problemas

### Error: "No module named 'pymysql'"
```bash
pip install pymysql
```

### Error: "Access denied for user 'root'@'localhost'"
- Verifica que XAMPP/MySQL esté ejecutándose
- Confirma que la contraseña en `settings.py` es correcta (vacía por defecto)

### Error: "Table doesn't exist"
```bash
python manage.py migrate
```

### Error: "STATIC_ROOT setting"
```bash
# En settings.py, agrega:
STATIC_ROOT = BASE_DIR / 'staticfiles'
```

### Problema con archivos media
- Verifica que la carpeta `media/` existe
- Revisa los permisos de escritura

## 📱 Funcionalidades Futuras

- [ ] Sistema de notificaciones por email
- [ ] Recordatorios automáticos de citas
- [ ] Agenda interactiva
- [ ] Reportes y estadísticas
- [ ] Integración con pasarelas de pago
- [ ] App móvil
- [ ] Telemedicina veterinaria

## 👥 Roles y Permisos

### Cliente
- Registrar mascotas
- Agendar citas
- Ver historial médico
- Comprar productos

### Veterinario
- Gestionar citas asignadas
- Crear historiales médicos
- Registrar vacunas
- Ver información de mascotas

### Administrador
- Acceso completo al sistema
- Gestión de usuarios
- Administración de inventario
- Reportes y estadísticas

## 📄 Licencia

Este proyecto es de código abierto y está disponible para uso educativo.

## 🤝 Contribuciones

Las contribuciones son bienvenidas. Por favor:
1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/AmazingFeature`)
3. Commit tus cambios (`git commit -m 'Add some AmazingFeature'`)
4. Push a la rama (`git push origin feature/AmazingFeature`)
5. Abre un Pull Request

## 📧 Contacto

Para preguntas o sugerencias, contacta al equipo de desarrollo.

---

**VetCare** - Cuidando de tus mascotas con amor 🐾
