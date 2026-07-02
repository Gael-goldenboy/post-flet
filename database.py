import sqlite3
import os

# Carpeta donde se guardará la base de datos
os.makedirs("database", exist_ok=True)

DB_PATH = "database/tienda.db"


# ---------------- CONEXIÓN ----------------
def conectar():
    return sqlite3.connect(DB_PATH)


# ---------------- TABLA VENTAS ----------------
def crear_tablas():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS ventas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        total REAL NOT NULL,
        fecha TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


# ---------------- TABLA PRODUCTOS ----------------
def crear_tabla_productos():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS productos (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        precio REAL NOT NULL,
        costo REAL NOT NULL,
        imagen TEXT
    )
    """)

    conn.commit()
    conn.close()


# ---------------- CONSULTAS ÚTILES ----------------

def obtener_ventas():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM ventas ORDER BY id DESC")
    datos = cursor.fetchall()

    conn.close()
    return datos


def obtener_productos():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM productos")
    datos = cursor.fetchall()

    conn.close()
    return datos