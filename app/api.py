# app/api.py

from fastapi import FastAPI, HTTPException
import sqlite3
from app.db import get_connection
from pydantic import BaseModel
from app.models import agregar_empresa, modificar_empresa, eliminar_empresa, obtener_id_empresa_por_nombre
from app.models import obtener_id_maquina_por_tipo_y_empresa, agregar_maquina, modificar_maquina, eliminar_maquina
from app.models import agregar_mantenimiento, modificar_mantenimiento, eliminar_mantenimiento, obtener_id_mantenimiento_por_tipo_y_fecha
from datetime import date


app = FastAPI()

from fastapi.middleware.cors import CORSMiddleware

origins = [
    "http://127.0.0.1:5500",  # Dirección desde donde servirás el frontend con Live Server
    "http://localhost:5500",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,      # Orígenes permitidos
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {"mensaje": "API de mantenimientos funcionando"}

@app.get("/empresas")
def get_empresas():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM empresas")
    rows = cursor.fetchall()

    empresas = []
    for row in rows:
        empresa = {
            "id": row[0],
            "nombre": row[1],
            "direccion": row[2],
            "telefono": row[3],
            "email": row[4],
            "latitud": row[5],
            "longitud": row[6],
            "tiene_deudas": bool(row[7])
        }
        empresas.append(empresa)

    conn.close()
    return empresas

@app.get("/empresas/{empresa_id}/maquinas")
def get_maquinas_de_empresa(empresa_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    # Verificamos si la empresa existe
    cursor.execute("SELECT * FROM empresas WHERE id = ?", (empresa_id,))
    empresa = cursor.fetchone()
    if empresa is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    # Obtenemos las máquinas de esa empresa
    cursor.execute("SELECT * FROM maquinas WHERE empresa_id = ?", (empresa_id,))
    maquinas_db = cursor.fetchall()

    maquinas = []
    for m in maquinas_db:
        maquina = {
            "id": m[0],
            "empresa_id": m[1],
            "tipo": m[2],
            "descripcion": m[3]
        }
        maquinas.append(maquina)

    conn.close()
    return maquinas

@app.get("/maquinas/{maquina_id}/mantenimientos")
def get_mantenimientos_de_maquina(maquina_id: int):
    conn = get_connection()
    cursor = conn.cursor()

    # Verificamos si la máquina existe
    cursor.execute("SELECT * FROM maquinas WHERE id = ?", (maquina_id,))
    maquina = cursor.fetchone()
    if maquina is None:
        conn.close()
        raise HTTPException(status_code=404, detail="Máquina no encontrada")

    # Obtenemos los mantenimientos
    cursor.execute("SELECT * FROM mantenimientos WHERE maquina_id = ?", (maquina_id,))
    mantenimientos_db = cursor.fetchall()

    mantenimientos = []
    for m in mantenimientos_db:
        mantenimiento = {
            "id": m[0],
            "maquina_id": m[1],
            "fecha_programada": m[2],
            "frecuencia": m[3],
            "realizado": bool(m[4]),
            "notas": m[5]
        }
        mantenimientos.append(mantenimiento)

    conn.close()
    return mantenimientos

@app.get("/mantenimientos")
def get_todos_los_mantenimientos():
    conn = get_connection()
    cursor = conn.cursor()

    query = """
        SELECT 
            m.id,
            m.fecha_programada,
            m.frecuencia,
            m.realizado,
            m.notas,

            maq.id as maquina_id,
            maq.tipo as tipo_maquina,

            emp.id as empresa_id,
            emp.nombre,
            emp.direccion,
            emp.latitud,
            emp.longitud,
            emp.tiene_deudas

        FROM mantenimientos m
        JOIN maquinas maq ON m.maquina_id = maq.id
        JOIN empresas emp ON maq.empresa_id = emp.id
    """

    cursor.execute(query)
    rows = cursor.fetchall()

    resultado = []
    for row in rows:
        mantenimiento = {
            "id": row[0],
            "fecha_programada": row[1],
            "frecuencia": row[2],
            "realizado": bool(row[3]),
            "notas": row[4],

            "maquina": {
                "id": row[5],
                "tipo": row[6]
            },

            "empresa": {
                "id": row[7],
                "nombre": row[8],
                "direccion": row[9],
                "latitud": row[10],
                "longitud": row[11],
                "tiene_deudas": bool(row[12])
            }
        }
        resultado.append(mantenimiento)

    conn.close()
    return resultado


############################################################## EMPRESAS ###########################################################
class EmpresaBase(BaseModel):
    nombre: str
    direccion: str
    telefono: str | None = None
    email: str | None = None
    latitud: float | None = None
    longitud: float | None = None
    tiene_deudas: bool = False

@app.post("/empresa")
def crear_empresa(empresa: EmpresaBase):
    agregar_empresa(**empresa.dict())
    return {"mensaje": "Empresa añadida correctamente"}

from typing import Optional

class EmpresaUpdate(BaseModel):
    nombre: Optional[str] = None
    direccion: Optional[str] = None
    telefono: Optional[str] = None
    email: Optional[str] = None
    latitud: Optional[float] = None
    longitud: Optional[float] = None
    tiene_deudas: Optional[bool] = None

@app.put("/empresa/{nombre}")
def modificar_empresa_por_nombre(nombre: str, empresa: EmpresaUpdate):
    id_empresa = obtener_id_empresa_por_nombre(nombre)
    if not id_empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")

    modificar_empresa(id_empresa, **empresa.model_dump(exclude_unset=True))
    return {"mensaje": "Empresa modificada correctamente"}

@app.delete("/empresa/{nombre}")
def eliminar_empresa_por_nombre(nombre: str):
    id_empresa = obtener_id_empresa_por_nombre(nombre)
    if not id_empresa:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    eliminar_empresa(id_empresa)
    return {"mensaje": "Empresa eliminada"}


############################################################## MAQUINAS ###########################################################

class MaquinaBase(BaseModel):
    tipo: str
    descripcion: str | None = None
    empresa: str  # nombre de empresa

@app.post("/maquina")
def crear_maquina(maquina: MaquinaBase):
    empresa_id = obtener_id_empresa_por_nombre(maquina.empresa)
    if not empresa_id:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    agregar_maquina(empresa_id, maquina.tipo, maquina.descripcion)

    return {"mensaje": "Máquina añadida"}

@app.put("/maquina")
def modificar_maquina_por_empresa_y_tipo(maquina: MaquinaBase):
    empresa_id = obtener_id_empresa_por_nombre(maquina.empresa)
    if not empresa_id:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    maquina_id = obtener_id_maquina_por_tipo_y_empresa(maquina.tipo, maquina.empresa)
    if not maquina_id:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    modificar_maquina(maquina_id, descripcion=maquina.descripcion)
    return {"mensaje": "Máquina modificada"}

@app.delete("/maquina")
def eliminar_maquina_por_empresa_y_tipo(maquina: MaquinaBase):
    empresa_id = obtener_id_empresa_por_nombre(maquina.empresa)
    if not empresa_id:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    maquina_id = obtener_id_maquina_por_tipo_y_empresa(maquina.tipo, maquina.empresa)
    if not maquina_id:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    eliminar_maquina(maquina_id)
    return {"mensaje": "Máquina eliminada"}



############################################################## MANTENIMIENTOS ###########################################################

class MantenimientoBase(BaseModel):
    empresa: str
    tipo: str
    fecha_programada: date
    frecuencia: str | None = None
    realizado: bool | None = None
    notas: str | None = None

@app.post("/mantenimiento")
def crear_mantenimiento(mant: MantenimientoBase):
    empresa_id = obtener_id_empresa_por_nombre(mant.empresa)
    if not empresa_id:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    maquina_id = obtener_id_maquina_por_tipo_y_empresa(mant.tipo, mant.empresa)
    if not maquina_id:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    agregar_mantenimiento(maquina_id, mant.fecha_programada, mant.frecuencia, mant.realizado or False, mant.notas)
    return {"mensaje": "Mantenimiento añadido"}

@app.put("/mantenimiento")
def editar_mantenimiento(mant: MantenimientoBase):
    empresa_id = obtener_id_empresa_por_nombre(mant.empresa)
    if not empresa_id:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    maquina_id = obtener_id_maquina_por_tipo_y_empresa(mant.tipo, mant.empresa)
    if not maquina_id:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    cursor = get_connection().cursor()
    cursor.execute(
        "SELECT id FROM mantenimientos WHERE maquina_id = ? AND fecha_programada = ?",
        (maquina_id, mant.fecha_programada)
    )
    fila = cursor.fetchone()
    if not fila:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    modificar_mantenimiento(fila[0], frecuencia=mant.frecuencia, realizado=mant.realizado, notas=mant.notas)
    return {"mensaje": "Mantenimiento modificado"}

@app.delete("/mantenimiento")
def eliminar_mant(mant: MantenimientoBase):
    empresa_id = obtener_id_empresa_por_nombre(mant.empresa)
    if not empresa_id:
        raise HTTPException(status_code=404, detail="Empresa no encontrada")
    maquina_id = obtener_id_maquina_por_tipo_y_empresa(mant.tipo, mant.empresa)
    if not maquina_id:
        raise HTTPException(status_code=404, detail="Máquina no encontrada")
    cursor = get_connection().cursor()
    cursor.execute(
        "SELECT id FROM mantenimientos WHERE maquina_id = ? AND fecha_programada = ?",
        (maquina_id, mant.fecha_programada)
    )
    fila = cursor.fetchone()
    if not fila:
        raise HTTPException(status_code=404, detail="Mantenimiento no encontrado")
    eliminar_mantenimiento(fila[0])
    return {"mensaje": "Mantenimiento eliminado"}



@app.get("/tablas")
def listar_tablas():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tablas = [tabla[0] for tabla in cursor.fetchall()]
    conn.close()
    return {"tablas": tablas}