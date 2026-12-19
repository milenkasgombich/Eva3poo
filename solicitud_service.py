class SolicitudService:
    ESTADOS_VALIDOS = ("Pendiente", "En proceso", "Resuelta", "Cerrada", "Cancelada")
    PRIORIDADES_VALIDAS = ("Baja", "Media", "Alta")
    TRANSICIONES_VALIDAS = {
        "Pendiente": ("En proceso",),
        "En proceso": ("Resuelta",),
        "Resuelta": ("Cerrada",),
        "Cerrada": (),
        "Cancelada": (),
    }

    def __init__(self, solicitud_repo, categoria_repo, usuario_repo, auth_service):
        self.solicitud_repo = solicitud_repo
        self.categoria_repo = categoria_repo
        self.usuario_repo = usuario_repo
        self.auth_service = auth_service

    def _exigir_sesion(self):
        if not self.auth_service.usuario_actual:
            raise PermissionError("Debe iniciar sesión para realizar esta acción.")
        return self.auth_service.usuario_actual

    def crear_solicitud(self, solicitante, descripcion, categoria_id, prioridad):
        usuario_actual = self._exigir_sesion()

        solicitante = solicitante.strip()
        descripcion = descripcion.strip()
        prioridad = prioridad.strip().capitalize()

        if not solicitante or not descripcion:
            raise ValueError("El solicitante y la descripción son obligatorios.")

        if prioridad not in self.PRIORIDADES_VALIDAS:
            raise ValueError("La prioridad debe ser 'Baja', 'Media' o 'Alta'.")

        categorias_activas = self.categoria_repo.listar_todas(solo_activas=True)
        if not any(c["id"] == categoria_id for c in categorias_activas):
            raise ValueError("La categoría seleccionada no existe o está inactiva.")

        solicitud_id = self.solicitud_repo.crear(
            solicitante, descripcion, categoria_id, prioridad, usuario_actual["id"]
        )
        return self.solicitud_repo.buscar_por_id(solicitud_id)

    def listar_solicitudes(self, solo_activas=True):
        self._exigir_sesion()
        return self.solicitud_repo.listar_todas(solo_activas=solo_activas)

    def buscar_solicitud(self, solicitud_id):
        self._exigir_sesion()
        solicitud = self.solicitud_repo.buscar_por_id(solicitud_id)
        if not solicitud:
            raise ValueError(f"No se encontró la solicitud con ID {solicitud_id}.")
        return solicitud

    def modificar_solicitud(self, solicitud_id, solicitante, descripcion, categoria_id, prioridad):
        self._exigir_sesion()

        solicitud = self.buscar_solicitud(solicitud_id)
        if solicitud["estado"] in ("Cerrada", "Cancelada") or solicitud["activo"] == 0:
            raise ValueError("No se puede modificar una solicitud cerrada o cancelada.")

        solicitante = solicitante.strip()
        descripcion = descripcion.strip()
        prioridad = prioridad.strip().capitalize()

        if not solicitante or not descripcion:
            raise ValueError("El solicitante y la descripción no pueden estar vacíos.")

        if prioridad not in self.PRIORIDADES_VALIDAS:
            raise ValueError("La prioridad debe ser 'Baja', 'Media' o 'Alta'.")

        categorias_activas = self.categoria_repo.listar_todas(solo_activas=True)
        if not any(c["id"] == categoria_id for c in categorias_activas):
            raise ValueError("La categoría seleccionada no existe o está inactiva.")

        return self.solicitud_repo.actualizar_datos(
            solicitud_id, solicitante, descripcion, categoria_id, prioridad
        )

    def cambiar_estado(self, solicitud_id, nuevo_estado, responsable_id=None):
        usuario_actual = self._exigir_sesion()
        solicitud = self.buscar_solicitud(solicitud_id)

        estado_actual = solicitud["estado"]
        permitidos = self.TRANSICIONES_VALIDAS.get(estado_actual, ())

        if nuevo_estado not in permitidos:
            raise ValueError(
                f"No se puede pasar de '{estado_actual}' a '{nuevo_estado}'. "
                f"Transiciones permitidas: {', '.join(permitidos) if permitidos else 'ninguna'}."
            )

        if nuevo_estado == "En proceso":
            if responsable_id is None:
                raise ValueError("Debe asignar un responsable para pasar a 'En proceso'.")

            usuarios = self.usuario_repo.listar_todos()
            responsable = next((u for u in usuarios if u["id"] == responsable_id and u["activo"] == 1), None)
            if not responsable:
                raise ValueError("El responsable indicado no existe o está inactivo.")

        return self.solicitud_repo.actualizar_estado(
            solicitud_id,
            estado_actual,
            nuevo_estado,
            usuario_actual["id"],
            responsable_id=responsable_id
        )

    def cancelar_solicitud(self, solicitud_id):
        usuario_actual = self._exigir_sesion()
        solicitud = self.buscar_solicitud(solicitud_id)

        if solicitud["estado"] in ("Cerrada", "Cancelada") or solicitud["activo"] == 0:
            raise ValueError("La solicitud ya se encuentra cerrada o cancelada.")

        return self.solicitud_repo.cancelar_logico(
            solicitud_id, solicitud["estado"], usuario_actual["id"]
        )

    def obtener_pendientes(self):
        self._exigir_sesion()
        return self.solicitud_repo.listar_pendientes()

    def obtener_resumen_por_estado(self):
        self._exigir_sesion()
        return self.solicitud_repo.contar_por_estado()

    def obtener_historial(self, solicitud_id):
        self._exigir_sesion()
        self.buscar_solicitud(solicitud_id)  # Verifica que el ID exista
        return self.solicitud_repo.obtener_historial(solicitud_id)

    def obtener_por_estado(self, estado):
        self._exigir_sesion()
        estado = estado.strip().capitalize()

        if estado not in self.ESTADOS_VALIDOS:
            estados = ", ".join(self.ESTADOS_VALIDOS)
            raise ValueError(f"Estado inválido. Opciones permitidas: {estados}.")

        return self.solicitud_repo.listar_por_estado(estado)