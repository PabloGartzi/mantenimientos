# populate.py

import sqlite3
from app.db import get_connection, init_db

def insertar_datos():
    init_db()  # Asegúrate de que las tablas existen

    conn = get_connection()
    cursor = conn.cursor()

    # Empresa de prueba
    cursor.execute("""
        INSERT INTO empresas (nombre, direccion, telefono, email, latitud, longitud, tiene_deudas)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        "Empresa Ejemplo S.L.",
        "Calle Mayor 1, Vitoria-Gasteiz",
        "945000111",
        "contacto@empresa-ejemplo.com",
        42.8467,  # Latitud aproximada
        -2.6716,  # Longitud aproximada
        0  # No tiene deudas
    ))

    empresa_id = cursor.lastrowid  # Obtener ID de la empresa insertada

    # Máquina de prueba
    cursor.execute("""
        INSERT INTO maquinas (empresa_id, tipo, descripcion)
        VALUES (?, ?, ?)
    """, (
        empresa_id,
        "Aire acondicionado - Marca X",
        "Unidad exterior de 2021"
    ))

    maquina_id = cursor.lastrowid

    # Mantenimiento de prueba
    cursor.execute("""
        INSERT INTO mantenimientos (maquina_id, fecha_programada, frecuencia, realizado, notas)
        VALUES (?, ?, ?, ?, ?)
    """, (
        maquina_id,
        "2025-08-15",
        "mensual",
        0,
        "Primera revisión tras instalación"
    ))

    conn.commit()
    conn.close()
    print("Datos de prueba insertados correctamente.")

if __name__ == "__main__":
    insertar_datos()
