class CategoriaService:
    def __init__(self, categoria_repo, auth_service):
        self.categoria_repo = categoria_repo
        self.auth_service = auth_service

    def crear_categoria(self, nombre, descripcion=""):
        self.auth_service.exigir_admin()

        nombre = nombre.strip()
        descripcion = descripcion.strip()

        if not nombre:
            raise ValueError("El nombre de la categoría es obligatorio.")

        categoria_id = self.categoria_repo.crear(nombre, descripcion)
        return {
            "id": categoria_id,
            "nombre": nombre,
            "descripcion": descripcion,
            "activo": 1
        }

    def listar_categorias(self, solo_activas=False):
        return self.categoria_repo.listar_todas(solo_activas=solo_activas)

    def modificar_categoria(self, categoria_id, nombre, descripcion=""):
        self.auth_service.exigir_admin()

        nombre = nombre.strip()
        descripcion = descripcion.strip()

        if not nombre:
            raise ValueError("El nombre de la categoría no puede estar vacío.")

        actualizado = self.categoria_repo.actualizar(categoria_id, nombre, descripcion)
        if not actualizado:
            raise ValueError(f"No se encontró una categoría con ID {categoria_id}.")

        return True

    def desactivar_categoria(self, categoria_id):
        self.auth_service.exigir_admin()

        categorias = self.categoria_repo.listar_todas()
        categoria = next((c for c in categorias if c["id"] == categoria_id), None)

        if categoria is None:
            raise ValueError(f"No se encontró una categoría con ID {categoria_id}.")

        if categoria["activo"] == 0:
            raise ValueError("La categoría ya se encuentra desactivada.")

        return self.categoria_repo.desactivar(categoria_id)