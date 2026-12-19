import sqlite3

class DatabaseManager:
    def __init__(self, db_path="soporte_tecnico.db"):
        self.db_path = db_path
        self.inicializar_tablas()

    def get_connection(self):
        conexion = sqlite3.connect(self.db_path)
        conexion.row_factory = sqlite3.Row  # Permite acceder a columnas por nombre
        conexion.execute("PRAGMA foreign_keys = ON")
        return conexion

    def inicializar_tablas(self):
        with self.get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS usuarios (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    nombre_completo TEXT NOT NULL,
                    rol TEXT NOT NULL CHECK(rol IN ('Administrador', 'Operador')),
                    password_hash TEXT NOT NULL,
                    activo INTEGER NOT NULL DEFAULT 1
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS categorias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nombre TEXT NOT NULL UNIQUE,
                    descripcion TEXT,
                    activo INTEGER NOT NULL DEFAULT 1
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS solicitudes (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    solicitante TEXT NOT NULL,
                    descripcion TEXT NOT NULL,
                    categoria_id INTEGER NOT NULL,
                    fecha_creacion TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    prioridad TEXT NOT NULL CHECK(prioridad IN ('Baja', 'Media', 'Alta')),
                    estado TEXT NOT NULL DEFAULT 'Pendiente' 
                        CHECK(estado IN ('Pendiente', 'En proceso', 'Resuelta', 'Cerrada', 'Cancelada')),
                    responsable_id INTEGER,
                    activo INTEGER NOT NULL DEFAULT 1,
                    FOREIGN KEY (categoria_id) REFERENCES categorias(id),
                    FOREIGN KEY (responsable_id) REFERENCES usuarios(id)
                )
            """)

            conn.execute("""
                CREATE TABLE IF NOT EXISTS historial_estados (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    solicitud_id INTEGER NOT NULL,
                    estado_anterior TEXT,
                    estado_nuevo TEXT NOT NULL,
                    usuario_id INTEGER NOT NULL,
                    fecha_cambio TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                    FOREIGN KEY (solicitud_id) REFERENCES solicitudes(id),
                    FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
                )
            """)