# 🐾 VetCare - Sistema de Gestión Veterinaria
## Instalación y Configuración

### ⚠️ PROBLEMA SOLUCIONADO
**El botón "Editar Perfil" ahora funciona correctamente!**

Se corrigió el archivo `templates/VetCareApp/perfil/ver.html` cambiando:
- ❌ ANTES: `<a href="#" class="btn btn-primary">`
- ✅ AHORA: `<a href="{% url 'editar_perfil' %}" class="btn btn-light btn-lg">`

### 📋 Requisitos Previos
- Python 3.8 o superior
- MySQL (XAMPP recomendado)
- pip (gestor de paquetes de Python)

### 🚀 Instalación Paso a Paso

#### 1. Crear la Base de Datos
Abre XAMPP y en phpMyAdmin ejecuta:
```sql
CREATE DATABASE vetcare_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

#### 2. Instalar Dependencias
```bash
pip install -r requirements.txt
```

Si tienes problemas con PyMySQL, instálalo manualmente:
```bash
pip install PyMySQL
```

#### 3. Configurar la Base de Datos
El archivo `VetCare/settings.py` ya está configurado para:
- Base de datos: `vetcare_db`
- Usuario: `root`
- Contraseña: (vacía)
- Host: `localhost`
- Puerto: `3306`

Si necesitas cambiar estos valores, edita el archivo `VetCare/settings.py`.

#### 4. Crear las Tablas (Migraciones)
```bash
python manage.py makemigrations
python manage.py migrate
```

#### 5. Crear un Superusuario
```bash
python manage.py createsuperuser
```

Te pedirá:
- RUT: (formato 12345678-9)
- Email: tu_email@ejemplo.com
- Nombre: Tu nombre
- Apellido: Tu apellido
- Contraseña: (mínimo 8 caracteres)

#### 6. Iniciar el Servidor
```bash
python manage.py runserver
```

#### 7. Acceder al Sistema
- **Página principal**: http://127.0.0.1:8000/
- **Panel de administración**: http://127.0.0.1:8000/admin/
- **Ver perfil**: http://127.0.0.1:8000/perfil/
- **Editar perfil**: http://127.0.0.1:8000/perfil/editar/

### ✅ Verificar que el Botón Funciona

1. Inicia sesión con tu usuario
2. Ve a tu perfil: http://127.0.0.1:8000/perfil/
3. Haz clic en el botón "Editar Perfil"
4. Deberías ser redirigido a: http://127.0.0.1:8000/perfil/editar/
5. Modifica tus datos y guarda los cambios

### 🔧 Solución de Problemas

#### Error: No se conecta a la base de datos
- Verifica que XAMPP/MySQL esté ejecutándose
- Confirma que la base de datos `vetcare_db` existe
- Revisa las credenciales en `VetCare/settings.py`

#### Error: No module named 'VetCareApp'
- Asegúrate de estar en el directorio raíz del proyecto
- Verifica que existe el archivo `VetCareApp/__init__.py`

#### Error al crear superusuario
- Usa el formato correcto de RUT: 12345678-9
- La contraseña debe tener mínimo 8 caracteres
- El email debe ser único

#### Los estilos CSS no se cargan
- Ejecuta: `python manage.py collectstatic`
- Presiona Ctrl+F5 en el navegador para limpiar caché

### 📁 Estructura del Proyecto

```
vetcare_expandido/
├── VetCare/                    # Configuración del proyecto
│   ├── settings.py            # Configuración principal
│   ├── urls.py                # URLs principales
│   ├── wsgi.py                # WSGI
│   └── asgi.py                # ASGI
├── VetCareApp/                 # Aplicación principal
│   ├── models.py              # Modelos de base de datos
│   ├── views.py               # Vistas principales
│   ├── views_auth.py          # Vistas de autenticación
│   ├── views_extras.py        # Vistas adicionales (INCLUYE editar_perfil)
│   ├── views_admin.py         # Vistas de administración
│   ├── forms.py               # Formularios
│   ├── urls.py                # URLs de la app
│   ├── admin.py               # Panel de administración
│   └── migrations/            # Migraciones
├── templates/                  # Plantillas HTML
│   └── VetCareApp/
│       └── perfil/
│           ├── ver.html       # ✅ ARCHIVO CORREGIDO
│           └── editar.html    # Formulario de edición
├── static/                     # Archivos estáticos
│   ├── css/
│   └── js/
├── manage.py                   # Comando principal Django
└── requirements.txt            # Dependencias

```

### 🎯 URLs Disponibles

```python
# Autenticación
/registro/              # Registro de nuevos usuarios
/login/                 # Iniciar sesión
/logout/                # Cerrar sesión

# Perfil (LO QUE NECESITABAS)
/perfil/                # Ver perfil ✅ CORREGIDO
/perfil/editar/         # Editar perfil ✅ FUNCIONA

# Mascotas
/mascotas/              # Lista de mascotas
/mascotas/registrar/    # Registrar mascota
/mascotas/<id>/         # Detalle de mascota

# Otros
/tienda/                # Tienda de productos
/adopcion/              # Mascotas en adopción
/citas/                 # Citas veterinarias
```

### 💡 Notas Importantes

1. **El cambio principal** está en `templates/VetCareApp/perfil/ver.html` línea 28
2. Las vistas ya existían correctamente en `views_extras.py`
3. Las URLs ya estaban configuradas en `urls.py`
4. El formulario ya existía en `forms.py`
5. **Solo faltaba corregir el href del botón** ✅ SOLUCIONADO

### 🎉 ¡Listo!

Tu sistema VetCare ahora tiene el botón de "Editar Perfil" funcionando correctamente.
Si tienes más problemas, revisa:
- Los logs en la consola donde corre el servidor
- La configuración de la base de datos
- Que todas las migraciones se ejecutaron correctamente

---
**Desarrollado con Django 4.2.7**
