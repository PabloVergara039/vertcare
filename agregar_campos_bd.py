"""
Script para agregar las columnas faltantes a la base de datos
Ejecutar: python agregar_campos_bd.py
"""

import pymysql
import sys

# Configuración de la base de datos
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': 'admin',  # CAMBIAR si tu contraseña es diferente
    'database': 'vetcare_db',
    'charset': 'utf8mb4'
}

# Comandos SQL a ejecutar
SQL_COMMANDS = [
    # Agregar columnas a Cita
    """
    ALTER TABLE VetCareApp_cita
    ADD COLUMN razon_cancelacion LONGTEXT NULL
    """,
    """
    ALTER TABLE VetCareApp_cita
    ADD COLUMN fecha_cancelacion DATETIME NULL
    """,
    """
    ALTER TABLE VetCareApp_cita
    ADD COLUMN cancelada_por_id BIGINT NULL
    """,
    """
    ALTER TABLE VetCareApp_cita
    ADD COLUMN reprogramada_desde_id BIGINT NULL
    """,
    # Agregar llaves foráneas
    """
    ALTER TABLE VetCareApp_cita
    ADD CONSTRAINT fk_cita_cancelada_por 
        FOREIGN KEY (cancelada_por_id) REFERENCES VetCareApp_usuario(id) ON DELETE SET NULL
    """,
    """
    ALTER TABLE VetCareApp_cita
    ADD CONSTRAINT fk_cita_reprogramada_desde 
        FOREIGN KEY (reprogramada_desde_id) REFERENCES VetCareApp_cita(id) ON DELETE SET NULL
    """,
    # Crear tabla Resena
    """
    CREATE TABLE IF NOT EXISTS VetCareApp_resena (
        id BIGINT AUTO_INCREMENT PRIMARY KEY,
        calificacion INT NOT NULL,
        comentario LONGTEXT NOT NULL,
        fecha_creacion DATETIME NOT NULL,
        moderada TINYINT(1) NOT NULL DEFAULT 1,
        cita_id BIGINT NOT NULL UNIQUE,
        usuario_id BIGINT NOT NULL,
        veterinario_id BIGINT NOT NULL,
        CONSTRAINT fk_resena_cita 
            FOREIGN KEY (cita_id) REFERENCES VetCareApp_cita(id) ON DELETE CASCADE,
        CONSTRAINT fk_resena_usuario 
            FOREIGN KEY (usuario_id) REFERENCES VetCareApp_usuario(id) ON DELETE CASCADE,
        CONSTRAINT fk_resena_veterinario 
            FOREIGN KEY (veterinario_id) REFERENCES VetCareApp_usuario(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4
    """
]

def main():
    print("=" * 70)
    print("  AGREGANDO CAMPOS NUEVOS A LA BASE DE DATOS VETCARE")
    print("=" * 70)
    print()
    
    # Conectar a la base de datos
    try:
        print("Conectando a la base de datos...")
        connection = pymysql.connect(**DB_CONFIG)
        cursor = connection.cursor()
        print("✅ Conexión exitosa\n")
    except Exception as e:
        print(f"❌ ERROR al conectar: {e}")
        print("\nVerifica:")
        print("  - MySQL está corriendo")
        print("  - La contraseña es correcta (actualmente: 'admin')")
        print("  - La base de datos 'vetcare_db' existe")
        sys.exit(1)
    
    # Ejecutar comandos SQL
    success_count = 0
    skip_count = 0
    error_count = 0
    
    for i, sql in enumerate(SQL_COMMANDS, 1):
        try:
            print(f"[{i}/{len(SQL_COMMANDS)}] Ejecutando comando...")
            cursor.execute(sql)
            connection.commit()
            print(f"  ✅ Exitoso")
            success_count += 1
        except pymysql.err.OperationalError as e:
            if "Duplicate column" in str(e) or "already exists" in str(e):
                print(f"  ⚠️  Ya existe (omitido)")
                skip_count += 1
            else:
                print(f"  ❌ ERROR: {e}")
                error_count += 1
        except Exception as e:
            print(f"  ❌ ERROR: {e}")
            error_count += 1
        print()
    
    # Verificar cambios
    print("=" * 70)
    print("VERIFICANDO CAMBIOS...")
    print("=" * 70)
    print()
    
    try:
        # Verificar columnas en Cita
        cursor.execute("SHOW COLUMNS FROM VetCareApp_cita WHERE Field LIKE '%cancelacion%' OR Field LIKE '%reprogramada%'")
        columnas = cursor.fetchall()
        
        print("Columnas nuevas en VetCareApp_cita:")
        if columnas:
            for col in columnas:
                print(f"  ✅ {col[0]}")
        else:
            print("  ⚠️  No se encontraron las columnas nuevas")
        print()
        
        # Verificar tabla Resena
        cursor.execute("SHOW TABLES LIKE 'VetCareApp_resena'")
        tabla_resena = cursor.fetchone()
        
        if tabla_resena:
            print("Tabla Resena:")
            print("  ✅ VetCareApp_resena creada")
            
            cursor.execute("DESCRIBE VetCareApp_resena")
            campos = cursor.fetchall()
            print(f"  📊 Campos: {len(campos)}")
            for campo in campos:
                print(f"     - {campo[0]} ({campo[1]})")
        else:
            print("  ⚠️  Tabla VetCareApp_resena no encontrada")
        print()
        
    except Exception as e:
        print(f"❌ Error en verificación: {e}\n")
    
    # Resumen
    print("=" * 70)
    print("RESUMEN")
    print("=" * 70)
    print(f"  ✅ Exitosos: {success_count}")
    print(f"  ⚠️  Omitidos (ya existían): {skip_count}")
    print(f"  ❌ Errores: {error_count}")
    print()
    
    if error_count == 0:
        print("🎉 ¡CAMBIOS APLICADOS EXITOSAMENTE!")
        print()
        print("SIGUIENTE PASO:")
        print("  1. Cerrar el servidor Django (Ctrl+C si está corriendo)")
        print("  2. python manage.py runserver")
        print("  3. Abrir http://localhost:8000")
        print()
    else:
        print("⚠️  Algunos comandos fallaron. Revisa los errores arriba.")
        print("     Puedes intentar ejecutar el SQL manualmente en MySQL Workbench.")
    
    # Cerrar conexión
    cursor.close()
    connection.close()
    print("=" * 70)

if __name__ == "__main__":
    main()
