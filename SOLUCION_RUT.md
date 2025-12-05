# 🔧 SOLUCIÓN: RUT no aparece en el perfil

## 🎯 Problema Identificado

El RUT no aparece en la página de perfil porque **el usuario no tiene RUT registrado en la base de datos**.

Esto puede pasar cuando:
- Se creó el usuario sin especificar RUT
- Se usó `createsuperuser` que no pide RUT por defecto
- El campo RUT está vacío/NULL

## ✅ Solución Rápida

### Opción 1: Agregar RUT desde el Admin de Django

1. **Iniciar el servidor**
   ```bash
   python manage.py runserver
   ```

2. **Ir al panel de administración**
   - URL: http://127.0.0.1:8000/admin/
   - Usuario: tu superusuario
   - Contraseña: la que creaste

3. **Editar el usuario**
   - Click en "Usuarios" o "VetCareApp → Usuarios"
   - Busca tu usuario (vicente salgado gonzale)
   - Click en el nombre del usuario
   - **Agregar el RUT** en el campo "RUT" (formato: 12345678-9)
   - Click en "Guardar"

4. **Verificar**
   - Ve a: http://127.0.0.1:8000/perfil/
   - Ahora debería aparecer tu RUT ✅

### Opción 2: Actualizar desde la Shell de Django

```bash
python manage.py shell
```

Luego ejecuta:
```python
from VetCareApp.models import Usuario

# Buscar tu usuario
usuario = Usuario.objects.get(email='admin123@gmail.com')

# Asignar un RUT (usa tu RUT real)
usuario.rut = '12345678-9'
usuario.save()

# Verificar
print(f"RUT guardado: {usuario.rut}")
exit()
```

## 🎨 Mejoras Realizadas en los Templates

### 1. Formulario de Edición (`editar.html`)
Ahora MUESTRA el RUT (pero deshabilitado para que no se pueda editar):

```html
<div class="mb-3">
    <label class="form-label"><i class="fas fa-id-card"></i> RUT</label>
    <input type="text" class="form-control" value="{{ user.rut }}" disabled>
    <small class="form-text text-muted">El RUT no puede ser modificado</small>
</div>
```

### 2. Vista de Perfil (`ver.html`)
Ahora muestra un mensaje de advertencia si el RUT está vacío:

```html
<div class="row mb-3">
    <div class="col-md-4"><strong>RUT:</strong></div>
    <div class="col-md-8">
        {% if user.rut %}
            {{ user.rut }}
        {% else %}
            <span class="text-danger">⚠️ No registrado - Contacta al administrador</span>
        {% endif %}
    </div>
</div>
```

## 📋 Formato Correcto del RUT

El RUT debe tener el formato: `12345678-9` o `1234567-K`

Ejemplos válidos:
- ✅ 12345678-9
- ✅ 1234567-K
- ✅ 11111111-1

Ejemplos inválidos:
- ❌ 123456789 (sin guión)
- ❌ 12.345.678-9 (con puntos)
- ❌ 12345678 (sin dígito verificador)

## 🔍 Verificar que Funciona

1. Agrega el RUT usando el admin o la shell
2. Ve a: http://127.0.0.1:8000/perfil/
3. Deberías ver tu RUT listado ✅
4. Click en "Editar Perfil"
5. También deberías ver tu RUT (deshabilitado) ✅

## ⚠️ Nota Importante

**El RUT NUNCA se debe poder editar** desde el formulario de edición de perfil porque:
- Es el identificador único del usuario
- Se usa como USERNAME para el login
- Cambiarlo rompería la autenticación
- Es como tu DNI/cédula - no cambia

Por eso:
- ✅ Se MUESTRA en el formulario (para que veas cuál es)
- ❌ Está DESHABILITADO (no se puede editar)
- ✅ Solo se puede cambiar desde el admin de Django

## 🎉 Resumen

1. **Problema:** RUT no aparece porque está vacío en la BD
2. **Solución:** Agregar el RUT desde el admin de Django
3. **Mejoras:** Ahora el formulario muestra el RUT (deshabilitado)
4. **Resultado:** El usuario puede ver su RUT en todo momento

---

**¿Dudas?** Revisa el admin de Django en http://127.0.0.1:8000/admin/
