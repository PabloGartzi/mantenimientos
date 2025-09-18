# app/models.py
import sqlite3
from datetime import date
create_tables_sql = """
CREATE TABLE IF NOT EXISTS empresas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    nombre TEXT NOT NULL,
    direccion TEXT NOT NULL,
    telefono TEXT,
    email TEXT,
    latitud REAL,
    longitud REAL,
    tiene_deudas BOOLEAN DEFAULT 0
);

CREATE TABLE IF NOT EXISTS maquinas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    empresa_id INTEGER NOT NULL,
    tipo TEXT,
    descripcion TEXT,
    FOREIGN KEY (empresa_id) REFERENCES empresas(id)
);

CREATE TABLE IF NOT EXISTS mantenimientos (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    maquina_id INTEGER NOT NULL,
    fecha_programada DATE NOT NULL,
    frecuencia TEXT CHECK (frecuencia IN ('mensual', 'trimestral', 'anual', 'otro')),
    realizado BOOLEAN DEFAULT 0,
    notas TEXT,
    FOREIGN KEY (maquina_id) REFERENCES maquinas(id)
);
"""

def get_connection():
    conn = sqlite3.connect("mantenimientos.db")
    conn.execute("PRAGMA foreign_keys = ON")  # Activar claves foráneas
    return conn

def crear_tablas():
    conn = get_connection()
    conn.executescript(create_tables_sql)
    conn.commit()
    conn.close()

# --- CRUD Empresas ---

def obtener_id_empresa_por_nombre(nombre):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT id FROM empresas WHERE nombre = ?", (nombre,))
    fila = cursor.fetchone()
    conn.close()
    if fila:
        return fila[0]
    else:
        return None

def agregar_empresa(nombre, direccion, telefono=None, email=None, latitud=None, longitud=None, tiene_deudas=False):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO empresas (nombre, direccion, telefono, email, latitud, longitud, tiene_deudas)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (nombre, direccion, telefono, email, latitud, longitud, int(tiene_deudas)))
    conn.commit()
    conn.close()

def modificar_empresa(id_empresa, nombre=None, direccion=None, telefono=None, email=None, latitud=None, longitud=None, tiene_deudas=False):
    conn = get_connection()
    cursor = conn.cursor()

    campos = []
    valores = []

    if nombre is not None:
        campos.append("nombre = ?")
        valores.append(nombre)
    if direccion is not None:
        campos.append("direccion = ?")
        valores.append(direccion)
    if telefono is not None:
        campos.append("telefono = ?")
        valores.append(telefono)
    if email is not None:
        campos.append("email = ?")
        valores.append(email)
    if latitud is not None:
        campos.append("latitud = ?")
        valores.append(latitud)
    if longitud is not None:
        campos.append("longitud = ?")
        valores.append(longitud)
    if tiene_deudas is not None:
        campos.append("tiene_deudas = ?")
        valores.append(int(tiene_deudas))  # Guardamos 0 o 1

    if not campos:
        # No hay campos para actualizar, salimos
        conn.close()
        return

    valores.append(id_empresa)
    sql = f"UPDATE empresas SET {', '.join(campos)} WHERE id = ?"
    cursor.execute(sql, valores)
    conn.commit()
    conn.close()

def eliminar_empresa(id_empresa):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM empresas WHERE id = ?", (id_empresa,))
    conn.commit()
    conn.close()

def listar_empresas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM empresas")
    filas = cursor.fetchall()
    conn.close()
    return filas

# --- CRUD Máquinas ---

def obtener_id_maquina_por_tipo_y_empresa(tipo_maquina, nombre_empresa):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT m.id FROM maquinas m
        JOIN empresas e ON m.empresa_id = e.id
        WHERE m.tipo = ? AND e.nombre = ?
    """, (tipo_maquina, nombre_empresa))
    fila = cursor.fetchone()
    conn.close()
    return fila[0] if fila else None

def agregar_maquina(empresa_id, tipo, descripcion=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO maquinas (empresa_id, tipo, descripcion)
        VALUES (?, ?, ?)
    """, (empresa_id, tipo, descripcion))
    conn.commit()
    conn.close()

def modificar_maquina(id_maquina, **kwargs):
    conn = get_connection()
    cursor = conn.cursor()
    campos = []
    valores = []
    for k, v in kwargs.items():
        campos.append(f"{k} = ?")
        valores.append(v)
    valores.append(id_maquina)
    sql = f"UPDATE maquinas SET {', '.join(campos)} WHERE id = ?"
    cursor.execute(sql, valores)
    conn.commit()
    conn.close()

def eliminar_maquina(id_maquina):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM maquinas WHERE id = ?", (id_maquina,))
    conn.commit()
    conn.close()

def listar_maquinas(empresa_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    if empresa_id:
        cursor.execute("SELECT * FROM maquinas WHERE empresa_id = ?", (empresa_id,))
    else:
        cursor.execute("SELECT * FROM maquinas")
    filas = cursor.fetchall()
    conn.close()
    return filas

# --- CRUD Mantenimientos ---

def obtener_id_mantenimiento_por_tipo_y_fecha(tipo_maquina, fecha_programada):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT mnt.id FROM mantenimientos mnt
        JOIN maquinas maq ON mnt.maquina_id = maq.id
        WHERE maq.tipo = ? AND mnt.fecha_programada = ?
    """, (tipo_maquina, fecha_programada))
    fila = cursor.fetchone()
    conn.close()
    return fila[0] if fila else None

def agregar_mantenimiento(maquina_id, fecha_programada, frecuencia, realizado=False, notas=None):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO mantenimientos (maquina_id, fecha_programada, frecuencia, realizado, notas)
        VALUES (?, ?, ?, ?, ?)
    """, (maquina_id, fecha_programada, frecuencia, int(realizado), notas))
    conn.commit()
    conn.close()

def modificar_mantenimiento(id_mantenimiento, **kwargs):
    conn = get_connection()
    cursor = conn.cursor()
    campos = []
    valores = []
    for k, v in kwargs.items():
        campos.append(f"{k} = ?")
        valores.append(v)
    valores.append(id_mantenimiento)
    sql = f"UPDATE mantenimientos SET {', '.join(campos)} WHERE id = ?"
    cursor.execute(sql, valores)
    conn.commit()
    conn.close()

def eliminar_mantenimiento(id_mantenimiento):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM mantenimientos WHERE id = ?", (id_mantenimiento,))
    conn.commit()
    conn.close()

def listar_mantenimientos(maquina_id=None):
    conn = get_connection()
    cursor = conn.cursor()
    if maquina_id:
        cursor.execute("SELECT * FROM mantenimientos WHERE maquina_id = ?", (maquina_id,))
    else:
        cursor.execute("SELECT * FROM mantenimientos")
    filas = cursor.fetchall()
    conn.close()
    return filas

# --- Ejemplo rápido ---
if __name__ == "__main__":
    crear_tablas()

    # Agregar empresa
    agregar_empresa("Empresa Ejemplo", "Calle Mayor 1", telefono="945000111", email="contacto@empresa-ejemplo.com", latitud=42.8467, longitud=-2.6716)

    # Listar empresas
    empresas = listar_empresas()
    print("Empresas:", empresas)

    # Agregar máquina para la empresa 1
    agregar_maquina(1, "Aire acondicionado", "Unidad exterior de 2021")

    # Listar máquinas de empresa 1
    maquinas = listar_maquinas(empresa_id=1)
    print("Máquinas de empresa 1:", maquinas)

    # Agregar mantenimiento para máquina 1
    agregar_mantenimiento(1, "2025-08-15", "mensual", False, "Primera revisión tras instalación")

    # Listar mantenimientos máquina 1
    mantenimientos = listar_mantenimientos(maquina_id=1)
    print("Mantenimientos de máquina 1:", mantenimientos)
