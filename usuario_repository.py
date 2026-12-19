import sqlite3

class UsuarioRepository:
    def __init__(self, db_manager):
        self.db = db_manager

    def buscar_por_username(self, username):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT id, username, nombre_completo, rol, password_hash, activo
                FROM usuarios
                WHERE username = ?
                """,
                (username.strip(),)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def crear(self, username, nombre_completo, rol, password_hash):
        try:
            with self.db.get_connection() as conn:
                conn.execute("BEGIN IMMEDIATE")
                cursor = conn.execute(
                    """
                    INSERT INTO usuarios (username, nombre_completo, rol, password_hash, activo)
                    VALUES (?, ?, ?, ?, 1)
                    """,
                    (username.strip(), nombre_completo.strip(), rol, password_hash)
                )
                return cursor.lastrowid
        except sqlite3.IntegrityError as error:
            raise ValueError("El nombre de usuario ya existe o los datos no son válidos.") from error

    def listar_todos(self):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "SELECT id, username, nombre_completo, rol, activo FROM usuarios"
            )
            return [dict(row) for row in cursor.fetchall()]

    def desactivar(self, usuario_id):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                "UPDATE usuarios SET activo = 0 WHERE id = ?",
                (usuario_id,)
            )
            return cursor.rowcount > 0

    def actualizar(self, usuario_id, nombre_completo, rol):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE usuarios
                SET nombre_completo = ?, rol = ?
                WHERE id = ?
                """,
                (nombre_completo.strip(), rol, usuario_id)
            )
            return cursor.rowcount > 0

    def contar_admins_activos(self):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT COUNT(*) as total
                FROM usuarios
                WHERE rol = 'Administrador' AND activo = 1
                """
            )
            return cursor.fetchone()["total"]