class SolicitudRepository:
    def __init__(self, db_manager):
        self.db = db_manager

    def crear(self, solicitante, descripcion, categoria_id, prioridad, usuario_id):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO solicitudes (solicitante, descripcion, categoria_id, prioridad, estado, activo)
                VALUES (?, ?, ?, ?, 'Pendiente', 1)
                """,
                (solicitante.strip(), descripcion.strip(), categoria_id, prioridad)
            )
            solicitud_id = cursor.lastrowid

            # Registramos el primer estado en el historial dentro de la misma transacción
            conn.execute(
                """
                INSERT INTO historial_estados (solicitud_id, estado_anterior, estado_nuevo, usuario_id)
                VALUES (?, NULL, 'Pendiente', ?)
                """,
                (solicitud_id, usuario_id)
            )
            return solicitud_id

    def buscar_por_id(self, solicitud_id):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT s.id, s.solicitante, s.descripcion, s.categoria_id,
                       c.nombre AS categoria_nombre, s.fecha_creacion, s.prioridad,
                       s.estado, s.responsable_id, u.nombre_completo AS responsable_nombre,
                       s.activo
                FROM solicitudes s
                JOIN categorias c ON s.categoria_id = c.id
                LEFT JOIN usuarios u ON s.responsable_id = u.id
                WHERE s.id = ?
                """,
                (solicitud_id,)
            )
            row = cursor.fetchone()
            return dict(row) if row else None

    def listar_todas(self, solo_activas=True):
        with self.db.get_connection() as conn:
            sql = """
                SELECT s.id, s.solicitante, s.descripcion, s.categoria_id,
                       c.nombre AS categoria_nombre, s.fecha_creacion, s.prioridad,
                       s.estado, s.responsable_id, u.nombre_completo AS responsable_nombre,
                       s.activo
                FROM solicitudes s
                JOIN categorias c ON s.categoria_id = c.id
                LEFT JOIN usuarios u ON s.responsable_id = u.id
            """
            if solo_activas:
                sql += " WHERE s.activo = 1"
            sql += " ORDER BY s.id DESC"

            cursor = conn.execute(sql)
            return [dict(row) for row in cursor.fetchall()]

    def actualizar_datos(self, solicitud_id, solicitante, descripcion, categoria_id, prioridad):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE solicitudes
                SET solicitante = ?, descripcion = ?, categoria_id = ?, prioridad = ?
                WHERE id = ? AND activo = 1
                """,
                (solicitante.strip(), descripcion.strip(), categoria_id, prioridad, solicitud_id)
            )
            return cursor.rowcount > 0

    def actualizar_estado(self, solicitud_id, estado_anterior, estado_nuevo, usuario_id, responsable_id=None):
        with self.db.get_connection() as conn:
            if responsable_id is not None:
                cursor = conn.execute(
                    """
                    UPDATE solicitudes
                    SET estado = ?, responsable_id = ?
                    WHERE id = ?
                    """,
                    (estado_nuevo, responsable_id, solicitud_id)
                )
            else:
                cursor = conn.execute(
                    """
                    UPDATE solicitudes
                    SET estado = ?
                    WHERE id = ?
                    """,
                    (estado_nuevo, solicitud_id)
                )

            if cursor.rowcount > 0:
                conn.execute(
                    """
                    INSERT INTO historial_estados (solicitud_id, estado_anterior, estado_nuevo, usuario_id)
                    VALUES (?, ?, ?, ?)
                    """,
                    (solicitud_id, estado_anterior, estado_nuevo, usuario_id)
                )
                return True
            return False

    def cancelar_logico(self, solicitud_id, estado_anterior, usuario_id):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                UPDATE solicitudes
                SET estado = 'Cancelada', activo = 0
                WHERE id = ?
                """,
                (solicitud_id,)
            )
            if cursor.rowcount > 0:
                conn.execute(
                    """
                    INSERT INTO historial_estados (solicitud_id, estado_anterior, estado_nuevo, usuario_id)
                    VALUES (?, ?, 'Cancelada', ?)
                    """,
                    (solicitud_id, estado_anterior, usuario_id)
                )
                return True
            return False

    def listar_pendientes(self):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT s.id, s.solicitante, s.descripcion, c.nombre AS categoria_nombre,
                       s.fecha_creacion, s.prioridad, s.estado,
                       u.nombre_completo AS responsable_nombre
                FROM solicitudes s
                JOIN categorias c ON s.categoria_id = c.id
                LEFT JOIN usuarios u ON s.responsable_id = u.id
                WHERE s.activo = 1 AND s.estado = 'Pendiente'
                ORDER BY s.id ASC
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    def contar_por_estado(self):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT estado, COUNT(*) AS total
                FROM solicitudes
                GROUP BY estado
                ORDER BY estado
                """
            )
            return [dict(row) for row in cursor.fetchall()]

    def obtener_historial(self, solicitud_id):
        with self.db.get_connection() as conn:
            cursor = conn.execute(
                """
                SELECT h.id, h.estado_anterior, h.estado_nuevo, h.fecha_cambio,
                       u.nombre_completo AS usuario_nombre
                FROM historial_estados h
                JOIN usuarios u ON h.usuario_id = u.id
                WHERE h.solicitud_id = ?
                ORDER BY h.id ASC
                """,
                (solicitud_id,)
            )
            return [dict(row) for row in cursor.fetchall()]

        def listar_por_estado(self, estado):
            with self.db.get_connection() as conn:
                cursor = conn.execute(
                """
                SELECT s.id, s.solicitante, s.descripcion, c.nombre AS categoria_nombre,
                       s.fecha_creacion, s.prioridad, s.estado,
                       u.nombre_completo AS responsable_nombre
                FROM solicitudes s
                JOIN categorias c ON s.categoria_id = c.id
                LEFT JOIN usuarios u ON s.responsable_id = u.id
                WHERE s.estado = ?
                ORDER BY s.id ASC
                """,
                (estado,)
            )
            return [dict(row) for row in cursor.fetchall()]