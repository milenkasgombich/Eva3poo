class MenuConsola:
    def __init__(self, auth_service, usuario_service, categoria_service, solicitud_service):
        self.auth_service = auth_service
        self.usuario_service = usuario_service
        self.categoria_service = categoria_service
        self.solicitud_service = solicitud_service

    def iniciar(self):
        """Flujo principal: primero pide login, luego muestra el menú."""
        while True:
            print("\n=== SISTEMA DE SOPORTE TÉCNICO ===")
            print("1. Iniciar sesión")
            print("0. Salir")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                self.flujo_login()
            elif opcion == "0":
                print("Hasta luego.")
                break
            else:
                print("Opción inválida.")

    def flujo_login(self):
        username = input("\nUsuario: ").strip()
        password = input("Contraseña: ").strip()

        usuario = self.auth_service.login(username, password)
        if not usuario:
            print("Credenciales inválidas o usuario desactivado.")
            return

        print(f"\nBienvenido/a, {usuario['nombre_completo']} ({usuario['rol']})")

        if usuario["rol"] == "Administrador":
            self.menu_admin()
        else:
            self.menu_operador()

    def menu_admin(self):
        """Menú principal para elegir qué módulo administrar."""
        while True:
            print("\n=== PANEL ADMINISTRADOR ===")
            print("1. Gestión de usuarios")
            print("2. Gestión de categorías")
            print("3. Gestión de solicitudes y reportes")
            print("0. Cerrar sesión")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                self.menu_usuarios_admin()
            elif opcion == "2":
                self.menu_categorias_admin()
            elif opcion == "3":
                self.menu_solicitudes()
            elif opcion == "0":
                self.auth_service.logout()
                print("Sesión cerrada.")
                break
            else:
                print("Opción inválida.")

    # ==========================
    # SUBMENÚ: USUARIOS (ADMIN)
    # ==========================
    def menu_usuarios_admin(self):
        while True:
            print("\n--- GESTIÓN DE USUARIOS (ADMIN) ---")
            print("1. Registrar usuario")
            print("2. Listar usuarios")
            print("3. Modificar usuario")
            print("4. Desactivar usuario")
            print("0. Volver al panel principal")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                self.opcion_registrar_usuario()
            elif opcion == "2":
                self.opcion_listar_usuarios()
            elif opcion == "3":
                self.opcion_modificar_usuario()
            elif opcion == "4":
                self.opcion_desactivar_usuario()
            elif opcion == "0":
                break
            else:
                print("Opción inválida.")

    def opcion_registrar_usuario(self):
        print("\n-- Registrar Nuevo Usuario --")
        username = input("Username: ")
        nombre = input("Nombre completo: ")
        rol = input("Rol (Administrador / Operador): ")
        password = input("Contraseña: ")

        try:
            nuevo = self.usuario_service.registrar_usuario(username, nombre, rol, password)
            print(f"Usuario '{nuevo['username']}' creado con ID {nuevo['id']}.")
        except (ValueError, PermissionError) as error:
            print(f"No se pudo registrar: {error}")

    def opcion_listar_usuarios(self):
        try:
            usuarios = self.usuario_service.listar_usuarios()
            if not usuarios:
                print("\nNo hay usuarios registrados.")
                return

            print("\n-- Lista de Usuarios --")
            for u in usuarios:
                estado = "Activo" if u["activo"] == 1 else "Inactivo"
                print(
                    f"ID: {u['id']} | {u['username']} | "
                    f"{u['nombre_completo']} | {u['rol']} | {estado}"
                )
        except PermissionError as error:
            print(f"Acceso denegado: {error}")

    def opcion_modificar_usuario(self):
        self.opcion_listar_usuarios()
        print("\n-- Modificar Usuario --")
        try:
            usuario_id = int(input("ID del usuario a modificar: "))
            nombre = input("Nuevo nombre completo: ")
            rol = input("Nuevo rol (Administrador / Operador): ")

            self.usuario_service.modificar_usuario(usuario_id, nombre, rol)
            print("Usuario modificado correctamente.")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def opcion_desactivar_usuario(self):
        self.opcion_listar_usuarios()
        print("\n-- Desactivar Usuario --")
        try:
            usuario_id = int(input("ID del usuario a desactivar: "))
            self.usuario_service.desactivar_usuario(usuario_id)
            print("Usuario desactivado correctamente.")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    # ==========================
    # SUBMENÚ: CATEGORÍAS (ADMIN)
    # ==========================
    def menu_categorias_admin(self):
        while True:
            print("\n--- GESTIÓN DE CATEGORÍAS (ADMIN) ---")
            print("1. Registrar categoría")
            print("2. Listar categorías")
            print("3. Modificar categoría")
            print("4. Desactivar categoría")
            print("0. Volver al panel principal")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                self.opcion_crear_categoria()
            elif opcion == "2":
                self.opcion_listar_categorias()
            elif opcion == "3":
                self.opcion_modificar_categoria()
            elif opcion == "4":
                self.opcion_desactivar_categoria()
            elif opcion == "0":
                break
            else:
                print("Opción inválida.")

    def opcion_crear_categoria(self):
        print("\n-- Registrar Nueva Categoría --")
        nombre = input("Nombre: ")
        descripcion = input("Descripción (opcional): ")

        try:
            nueva = self.categoria_service.crear_categoria(nombre, descripcion)
            print(f"Categoría '{nueva['nombre']}' creada con ID {nueva['id']}.")
        except (ValueError, PermissionError) as error:
            print(f"No se pudo registrar: {error}")

    def opcion_listar_categorias(self):
        categorias = self.categoria_service.listar_categorias(solo_activas=False)
        if not categorias:
            print("\nNo hay categorías registradas.")
            return

        print("\n-- Lista de Categorías --")
        for c in categorias:
            estado = "Activa" if c["activo"] == 1 else "Inactiva"
            print(f"ID: {c['id']} | {c['nombre']} | {c['descripcion']} | {estado}")

    def opcion_modificar_categoria(self):
        self.opcion_listar_categorias()
        print("\n-- Modificar Categoría --")
        try:
            categoria_id = int(input("ID de la categoría a modificar: "))
            nombre = input("Nuevo nombre: ")
            descripcion = input("Nueva descripción: ")

            self.categoria_service.modificar_categoria(categoria_id, nombre, descripcion)
            print("Categoría modificada correctamente.")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def opcion_desactivar_categoria(self):
        self.opcion_listar_categorias()
        print("\n-- Desactivar Categoría --")
        try:
            categoria_id = int(input("ID de la categoría a desactivar: "))
            self.categoria_service.desactivar_categoria(categoria_id)
            print("Categoría desactivada correctamente.")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def menu_operador(self):
        """Menú principal para el rol Operador."""
        while True:
            print("\n=== PANEL OPERADOR ===")
            print("1. Gestión de solicitudes y reportes")
            print("0. Cerrar sesión")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                self.menu_solicitudes()
            elif opcion == "0":
                self.auth_service.logout()
                print("Sesión cerrada.")
                break
            else:
                print("Opción inválida.")

    # ===================================
    # SUBMENÚ: SOLICITUDES Y REPORTES
    # ===================================
    def menu_solicitudes(self):
        while True:
            print("\n--- GESTIÓN DE SOLICITUDES Y REPORTES ---")
            print("1. Registrar nueva solicitud")
            print("2. Listar solicitudes activas")
            print("3. Modificar solicitud")
            print("4. Cambiar estado de solicitud")
            print("5. Cancelar solicitud")
            print("6. Ver historial de una solicitud")
            print("7. Reporte: solicitudes pendientes")
            print("8. Reporte: resumen por estado")
            print("9. Reporte: filtrar solicitudes por estado")
            print("0. Volver")
            opcion = input("Seleccione una opción: ").strip()

            if opcion == "1":
                self.opcion_crear_solicitud()
            elif opcion == "2":
                self.opcion_listar_solicitudes()
            elif opcion == "3":
                self.opcion_modificar_solicitud()
            elif opcion == "4":
                self.opcion_cambiar_estado()
            elif opcion == "5":
                self.opcion_cancelar_solicitud()
            elif opcion == "6":
                self.opcion_ver_historial()
            elif opcion == "7":
                self.opcion_reporte_pendientes()
            elif opcion == "8":
                self.opcion_reporte_por_estado()
            elif opcion == "9":
                self.opcion_filtrar_por_estado()
            elif opcion == "0":
                break
            else:
                print("Opción inválida.")

    def _mostrar_categorias_activas(self):
        categorias = self.categoria_service.listar_categorias(solo_activas=True)
        print("\nCategorías activas:")
        for c in categorias:
            print(f"  ID: {c['id']} | {c['nombre']}")
        return categorias

    def opcion_crear_solicitud(self):
        print("\n-- Registrar Nueva Solicitud --")
        try:
            solicitante = input("Solicitante: ")
            descripcion = input("Descripción del problema: ")
            if not self._mostrar_categorias_activas():
                print("No hay categorías activas.")
                return
            categoria_id = int(input("ID de la categoría: "))
            prioridad = input("Prioridad (Baja / Media / Alta): ")

            nueva = self.solicitud_service.crear_solicitud(
                solicitante, descripcion, categoria_id, prioridad
            )
            print(f"Solicitud creada con ID {nueva['id']} (Estado: {nueva['estado']}).")
        except (ValueError, PermissionError) as error:
            print(f"No se pudo crear: {error}")

    def opcion_listar_solicitudes(self):
        solicitudes = self.solicitud_service.listar_solicitudes(solo_activas=True)
        if not solicitudes:
            print("\nNo hay solicitudes activas.")
            return

        print("\n-- Solicitudes Activas --")
        for s in solicitudes:
            responsable = s["responsable_nombre"] or "Sin asignar"
            print(
                f"ID: {s['id']} | {s['solicitante']} | Cat: {s['categoria_nombre']} | "
                f"Prioridad: {s['prioridad']} | Estado: {s['estado']} | Resp: {responsable}\n"
                f"   Desc: {s['descripcion']} | Creada: {s['fecha_creacion']}"
            )

    def opcion_modificar_solicitud(self):
        self.opcion_listar_solicitudes()
        print("\n-- Modificar Solicitud --")
        try:
            solicitud_id = int(input("ID de la solicitud a modificar: "))
            solicitante = input("Nuevo solicitante: ")
            descripcion = input("Nueva descripción: ")
            self._mostrar_categorias_activas()
            categoria_id = int(input("Nuevo ID de categoría: "))
            prioridad = input("Nueva prioridad (Baja / Media / Alta): ")

            self.solicitud_service.modificar_solicitud(
                solicitud_id, solicitante, descripcion, categoria_id, prioridad
            )
            print("Solicitud modificada correctamente.")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def opcion_cambiar_estado(self):
        self.opcion_listar_solicitudes()
        print("\n-- Cambiar Estado de Solicitud --")
        try:
            solicitud_id = int(input("ID de la solicitud: "))
            print("Estados posibles: En proceso | Resuelta | Cerrada")
            nuevo_estado = input("Nuevo estado: ").strip()

            responsable_id = None
            if nuevo_estado == "En proceso":
                usuario_actual = self.auth_service.usuario_actual
                if usuario_actual["rol"] == "Administrador":
                    self.opcion_listar_usuarios()
                else:
                    print(f"Sugerencia: tu ID de usuario actual es {usuario_actual['id']}.")
                responsable_id = int(input("ID del responsable: "))

            self.solicitud_service.cambiar_estado(
                solicitud_id, nuevo_estado, responsable_id=responsable_id
            )
            print(f"Estado actualizado a '{nuevo_estado}'.")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def opcion_cancelar_solicitud(self):
        self.opcion_listar_solicitudes()
        print("\n-- Cancelar Solicitud --")
        try:
            solicitud_id = int(input("ID de la solicitud a cancelar: "))
            self.solicitud_service.cancelar_solicitud(solicitud_id)
            print("Solicitud cancelada correctamente (eliminación lógica).")
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def opcion_ver_historial(self):
        print("\n-- Historial de Estados --")
        try:
            solicitud_id = int(input("ID de la solicitud: "))
            historial = self.solicitud_service.obtener_historial(solicitud_id)
            for h in historial:
                anterior = h["estado_anterior"] or "(Inicio)"
                print(
                    f"[{h['fecha_cambio']}] {anterior} -> {h['estado_nuevo']} "
                    f"(por {h['usuario_nombre']})"
                )
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")

    def opcion_reporte_pendientes(self):
        pendientes = self.solicitud_service.obtener_pendientes()
        if not pendientes:
            print("\nNo hay solicitudes pendientes.")
            return

        print("\n-- Reporte: Solicitudes Pendientes --")
        for s in pendientes:
            print(
                f"ID: {s['id']} | {s['solicitante']} | Cat: {s['categoria_nombre']} | "
                f"Prioridad: {s['prioridad']} | Creada: {s['fecha_creacion']}"
            )

    def opcion_reporte_por_estado(self):
        resumen = self.solicitud_service.obtener_resumen_por_estado()
        if not resumen:
            print("\nNo hay solicitudes registradas.")
            return

        print("\n-- Reporte: Total por Estado --")
        for fila in resumen:
            print(f"  {fila['estado']}: {fila['total']}")

    def opcion_filtrar_por_estado(self):
        print("\n-- Filtrar Solicitudes por Estado --")
        print("Estados: Pendiente | En proceso | Resuelta | Cerrada | Cancelada")
        estado = input("Ingrese el estado a filtrar: ")

        try:
            solicitudes = self.solicitud_service.obtener_por_estado(estado)
            if not solicitudes:
                print(f"No hay solicitudes en estado '{estado.strip().capitalize()}'.")
                return

            for s in solicitudes:
                responsable = s["responsable_nombre"] or "Sin asignar"
                print(
                    f"ID: {s['id']} | {s['solicitante']} | Cat: {s['categoria_nombre']} | "
                    f"Prioridad: {s['prioridad']} | Estado: {s['estado']} | Resp: {responsable}\n"
                    f"   Desc: {s['descripcion']} | Creada: {s['fecha_creacion']}"
                )
        except (ValueError, PermissionError) as error:
            print(f"Error: {error}")