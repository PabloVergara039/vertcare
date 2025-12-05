-- SCRIPT SQL PARA VERIFICAR MASCOTAS
-- Ejecutar en MySQL para diagnosticar el problema de mascotas

-- 1. Seleccionar la base de datos
USE vetcare_db;

-- 2. Ver estructura de la tabla mascotas
DESCRIBE VetCareApp_mascota;

-- 3. Ver TODAS las mascotas registradas
SELECT 
    id,
    nombre,
    especie,
    raza,
    propietario_id,
    activo,
    fecha_registro
FROM VetCareApp_mascota;

-- 4. Ver mascotas activas solamente
SELECT 
    id,
    nombre,
    especie,
    propietario_id,
    fecha_registro
FROM VetCareApp_mascota
WHERE activo = 1;

-- 5. Ver usuarios y cuántas mascotas tienen
SELECT 
    u.id,
    u.username,
    u.first_name,
    u.last_name,
    u.rol,
    COUNT(m.id) as total_mascotas
FROM VetCareApp_usuario u
LEFT JOIN VetCareApp_mascota m ON m.propietario_id = u.id
GROUP BY u.id;

-- 6. Ver mascotas de un usuario específico (reemplaza 'TU_RUT' con tu RUT)
SELECT 
    m.id,
    m.nombre,
    m.especie,
    m.raza,
    m.activo,
    m.fecha_registro,
    u.username,
    u.first_name
FROM VetCareApp_mascota m
INNER JOIN VetCareApp_usuario u ON m.propietario_id = u.id
WHERE u.username = 'TU_RUT';  -- Cambiar por tu RUT (ej: '12345678-9')

-- 7. Ver mascotas inactivas (si hay)
SELECT 
    id,
    nombre,
    especie,
    propietario_id,
    activo,
    fecha_registro
FROM VetCareApp_mascota
WHERE activo = 0;

-- 8. Activar todas las mascotas (por si acaso)
UPDATE VetCareApp_mascota SET activo = 1;

-- 9. Ver el último registro de mascota
SELECT 
    id,
    nombre,
    especie,
    propietario_id,
    activo,
    fecha_registro
FROM VetCareApp_mascota
ORDER BY fecha_registro DESC
LIMIT 1;

-- 10. Ver si hay mascotas duplicadas
SELECT 
    nombre,
    propietario_id,
    COUNT(*) as cantidad
FROM VetCareApp_mascota
GROUP BY nombre, propietario_id
HAVING cantidad > 1;
