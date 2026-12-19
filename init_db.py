from database_manager import DatabaseManager
from usuario_repository import UsuarioRepository
from auth_service import AuthService

def inicializar_datos():
    db = DatabaseManager()
    user_repo = UsuarioRepository(db)
    auth = AuthService(user_repo)
    # ... el resto del archivo déjalo exactamente igual

    # 1. Crear usuarios ficticios (1 Admin, 1 Operador)
    usuarios_prueba = [
        ("admin", "Ana Morales", "Administrador", "Admin1234"),
        ("operador1", "Carlos Díaz", "Operador", "Oper1234"),
    ]
    for username, nombre, rol, clave in usuarios_prueba:
        if not user_repo.buscar_por_username(username):
            clave_hash = auth.hash_password(clave)
            user_repo.crear(username, nombre, rol, clave_hash)

    # 2. Crear categorías base
    categorias_base = [
        ("Redes", "Problemas de conectividad, Wi-Fi o VPN"),
        ("Hardware", "Fallas en equipos, impresoras o periféricos"),
        ("Software", "Instalación y errores de aplicaciones"),
        ("Accesos", "Creación y desbloqueo de cuentas")
    ]
    with db.get_connection() as conn:
        for nombre, desc in categorias_base:
            conn.execute(
                "INSERT OR IGNORE INTO categorias (nombre, descripcion) VALUES (?, ?)",
                (nombre, desc)
            )

    print("Base de datos inicializada con éxito.")

if __name__ == "__main__":
    inicializar_datos()