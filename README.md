# 🛠️ Gestión de Mantenimientos

Aplicación web para la **gestión de empresas, máquinas y mantenimientos**.  
Permite añadir, modificar y eliminar registros desde formularios, y visualizar los mantenimientos en un mapa interactivo con **Leaflet**.

---

## 📂 Estructura del proyecto

├── app/
│ ├── main.py # Punto de entrada (FastAPI)
│ ├── models.py # Definición de tablas y funciones CRUD
│ └── database.db # Base de datos SQLite
├── static/
│ ├── index.html # Mapa interactivo con Leaflet
│ ├── empresas.html # Formulario para empresas
│ ├── maquinas.html # Formulario para máquinas
│ └── mantenimientos.html # Formulario para mantenimientos
├── requirements.txt # Dependencias del proyecto
└── README.md # Documentación



---

## ⚙️ Requisitos

- [Python 3.10+](https://www.python.org/downloads/)
- pip (gestor de paquetes de Python)

### Dependencias principales
- FastAPI
- Uvicorn
- Pandas (opcional, para visualizar tablas)
- Jinja2 (si luego quieres templates en lugar de HTML estático)

Instálalas con:

```bash
pip install -r requirements.txt



🚀 Cómo ejecutar el proyecto

Clonar el repositorio:
git clone https://github.com/tuusuario/tu-repo.git
cd tu-repo

(Opcional pero recomendado) Crear un entorno virtual:
python -m venv venv

Activar:
En Windows: venv\Scripts\activate
En Linux/Mac: source venv/bin/activate

Instalar dependencias:
pip install -r requirements.txt

Ejecutar la API:
uvicorn app.main:app --reload

Esto levanta el servidor en:
👉 http://127.0.0.1:8000

Documentación interactiva (Swagger UI):
👉 http://127.0.0.1:8000/docs

🌍 Interfaz web

Los formularios y el mapa están en la carpeta static/.
Para verlos:
Instala la extensión Live Server (en VS Code).
Haz clic derecho en cualquier HTML (ej: index.html) y elige "Open with Live Server".
Asegúrate de que el backend (uvicorn) está corriendo al mismo tiempo.
index.html → mapa con los mantenimientos.
empresas.html → CRUD de empresas.
maquinas.html → CRUD de máquinas.
mantenimientos.html → CRUD de mantenimientos.

🗄️ Base de datos

El proyecto usa SQLite, con las tablas:

empresas
maquinas
mantenimientos

Puedes abrir app/database.db con DB Browser for SQLite o con pandas:

    import sqlite3
    import pandas as pd

    conn = sqlite3.connect("app/database.db")
    df = pd.read_sql_query("SELECT * FROM empresas", conn)
    print(df)

✅ Estado del proyecto
 CRUD de empresas
 CRUD de máquinas
 CRUD de mantenimientos
 Visualización en mapa con Leaflet
 Sistema de login/usuarios (pendiente)
 Despliegue en servidor (pendiente)

📜 Licencia
Este proyecto está bajo la licencia MIT.
Eres libre de usarlo, modificarlo y compartirlo.

✨ Créditos

Desarrollado usando FastAPI + SQLite + Leaflet.