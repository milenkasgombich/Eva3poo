import sqlite3

class CategoriaRepository:
    def __init__(self, db_manager):
        self.db = db_manager

    def crear(self, nombre, descripcion):
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    """
                    INSERT INTO categorias (nombre, descripcion, activo)
                    VALUES (?, ?, 1)
                    """,
                    (nombre.strip(), descripcion.strip())
                )
                return cursor.lastrowid
        except sqlite3.IntegrityError as error:
            raise ValueError("Ya existe una categoría con ese nombre.") from error

    def listar_todas(self, solo_activas=False):
        with self.db.get_connection() as conn:
            if solo_activas:
                cursor = conn.execute(
                    "SELECT id, nombre, descripcion, activo FROM categorias WHERE activo = 1 ORDER BY id"
                )
            else:
                cursor = conn.execute(
                    "SELECT id, nombre, descripcion, activo FROM categorias ORDER BY id"
                )
            return [dict(row) for row in cursor.fetchall()]

    def actualizar(self, categoria_id, nombre, descripcion):
        try:
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                    """
                    UPDATE categorias
                    SET nombre = ?, descripcion = ?
                    WHERE id = ?
                    """,
                    (nombre.strip(), descripcion.strip(), categoria_id)
                )
                return cursor.rowcount > 0
        except sqlite3.IntegrityError as error:
            raise ValueError("Ya existe otra categoría con ese nombre.") from error

    def desactivar(self, categoria_id):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE categorias SET activo = 0 WHERE id = ?",
                (categoria_id,)
            )
            return cursor.rowcount > 0