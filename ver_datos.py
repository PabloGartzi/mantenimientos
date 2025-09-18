# ver_datos.py
import sqlite3
import pandas as pd
from app.db import get_connection

def mostrar_datos():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM empresas")
    empresas = cursor.fetchall()

    for empresa in empresas:
        empresa_id, nombre, direccion, telefono, email, lat, lon, tiene_deudas = empresa
        print(f"\n📍 Empresa: {nombre}")
        print(f"   Dirección: {direccion}")
        print(f"   Teléfono: {telefono}")
        print(f"   Email: {email}")
        print(f"   Ubicación: ({lat}, {lon})")
        print(f"   Deuda: {'Sí' if tiene_deudas else 'No'}")

        # Buscar máquinas
        cursor.execute("SELECT * FROM maquinas WHERE empresa_id = ?", (empresa_id,))
        maquinas = cursor.fetchall()

        if not maquinas:
            print("   ❌ No tiene máquinas registradas.")
        else:
            for maquina in maquinas:
                maquina_id, _, tipo, descripcion = maquina
                print(f"\n   🛠 Máquina: {tipo}")
                print(f"      Descripción: {descripcion}")

                # Buscar mantenimientos
                cursor.execute("SELECT * FROM mantenimientos WHERE maquina_id = ?", (maquina_id,))
                mantenimientos = cursor.fetchall()

                if not mantenimientos:
                    print("      ❌ No hay mantenimientos registrados.")
                else:
                    for mant in mantenimientos:
                        _, _, fecha, frecuencia, realizado, notas = mant
                        print(f"      📅 Mantenimiento: {fecha} - Frecuencia: {frecuencia}")
                        print(f"         Realizado: {'Sí' if realizado else 'No'}")
                        print(f"         Notas: {notas}")

    conn.close()


def mostrar_base():
    conn = sqlite3.connect("mantenimientos.db")

    # Ver tabla empresas
    df = pd.read_sql_query("SELECT * FROM empresas", conn)
    print(df)

    # Ver tabla maquinas
    df2 = pd.read_sql_query("SELECT * FROM maquinas", conn)
    print(df2)

    # Ver tabla mantenimientos
    df3 = pd.read_sql_query("SELECT * FROM mantenimientos", conn)
    print(df3)

    conn.close()

if __name__ == "__main__":
    mostrar_datos()
    mostrar_base()