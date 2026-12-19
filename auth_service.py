import hmac
import hashlib
import secrets
import os

class AuthService:
    def __init__(self, usuario_repo):
        self.usuario_repo = usuario_repo
        self.usuario_actual = None

    def hash_password(self, password):
        if not isinstance(password, str) or len(password.strip()) < 4:
            raise ValueError("La contraseña debe tener al menos 4 caracteres.")

        sal = secrets.token_bytes(16)
        hash_bytes = hashlib.pbkdf2_hmac(
            "sha256",
            password.encode("utf-8"),
            sal,
            600_000
        )
        return f"pbkdf2_sha256$600000${sal.hex()}${hash_bytes.hex()}"

    def verificar_password(self, password, hash_almacenado):
        if not isinstance(password, str) or not hash_almacenado:
            return False
        try:
            algoritmo, iteraciones, sal_hex, hash_hex = hash_almacenado.split("$")
            if algoritmo != "pbkdf2_sha256" or iteraciones != "600000":
                return False

            sal = bytes.fromhex(sal_hex)
            hash_guardado = bytes.fromhex(hash_hex)

            if len(sal) != 16 or len(hash_guardado) != 32:
                return False

            hash_ingresado = hashlib.pbkdf2_hmac(
                "sha256",
                password.encode("utf-8"),
                sal,
                int(iteraciones)
            )
            return hmac.compare_digest(hash_ingresado, hash_guardado)
        except (ValueError, AttributeError):
            return False

    def login(self, username, password):
        usuario = self.usuario_repo.buscar_por_username(username)

        if usuario is None or usuario["activo"] == 0:
            return None

        if self.verificar_password(password, usuario["password_hash"]):
            # Guardamos sesión sin exponer el hash en memoria innecesariamente
            self.usuario_actual = {
                "id": usuario["id"],
                "username": usuario["username"],
                "nombre_completo": usuario["nombre_completo"],
                "rol": usuario["rol"]
            }
            return self.usuario_actual

        return None

    def logout(self):
        self.usuario_actual = None

    def exigir_admin(self):
        if not self.usuario_actual or self.usuario_actual["rol"] != "Administrador":
            raise PermissionError("Acceso denegado: se requiere perfil de Administrador.")

    
class UsuarioService:
    def __init__(self, usuario_repo, auth_service):
        self.usuario_repo = usuario_repo
        self.auth_service = auth_service

    def registrar_usuario(self, username, nombre_completo, rol, password):
        self.auth_service.exigir_admin()

        username = username.strip().lower()
        nombre_completo = nombre_completo.strip()
        rol = rol.strip()

        if not username or not nombre_completo or not password or not rol:
            raise ValueError("Todos los campos son obligatorios.")

        if rol not in ("Administrador", "Operador"):
            raise ValueError("El rol debe ser 'Administrador' u 'Operador'.")

        if self.usuario_repo.buscar_por_username(username):
            raise ValueError("El nombre de usuario ya existe.")

        password_hash = self.auth_service.hash_password(password)
        usuario_id = self.usuario_repo.crear(username, nombre_completo, rol, password_hash)

        return {
            "id": usuario_id,
            "username": username,
            "nombre_completo": nombre_completo,
            "rol": rol,
            "activo": 1,
        }

    def listar_usuarios(self):
        self.auth_service.exigir_admin()
        return self.usuario_repo.listar_todos()

    def modificar_usuario(self, usuario_id, nombre_completo, rol):
        self.auth_service.exigir_admin()

        nombre_completo = nombre_completo.strip()
        rol = rol.strip()

        if not nombre_completo:
            raise ValueError("El nombre no puede estar vacío.")

        if rol not in ("Administrador", "Operador"):
            raise ValueError("El rol debe ser 'Administrador' u 'Operador'.")

        actualizado = self.usuario_repo.actualizar(usuario_id, nombre_completo, rol)
        if not actualizado:
            raise ValueError(f"No se encontró usuario con ID {usuario_id}.")

        return True

    def desactivar_usuario(self, usuario_id):
        self.auth_service.exigir_admin()

        usuarios = self.usuario_repo.listar_todos()
        usuario = next((u for u in usuarios if u["id"] == usuario_id), None)

        if usuario is None:
            raise ValueError(f"No se encontró un usuario con ID {usuario_id}.")

        if usuario["activo"] == 0:
            raise ValueError("El usuario ya se encuentra desactivado.")

        if usuario["rol"] == "Administrador":
            admins_activos = self.usuario_repo.contar_admins_activos()
            if admins_activos <= 1:
                raise ValueError("No se puede desactivar al único Administrador activo.")

        return self.usuario_repo.desactivar(usuario_id)
        