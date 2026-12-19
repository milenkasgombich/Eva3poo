from database_manager import DatabaseManager
from usuario_repository import UsuarioRepository
from categoriaRepository import CategoriaRepository
from solicitud_repository import SolicitudRepository
from auth_service import AuthService, UsuarioService
from categoriaService import CategoriaService
from solicitud_service import SolicitudService
from menu import MenuConsola

def main():
    db = DatabaseManager()
    usuario_repo = UsuarioRepository(db)
    categoria_repo = CategoriaRepository(db)
    solicitud_repo = SolicitudRepository(db)

    auth_service = AuthService(usuario_repo)
    usuario_service = UsuarioService(usuario_repo, auth_service)
    categoria_service = CategoriaService(categoria_repo, auth_service)
    solicitud_service = SolicitudService(
        solicitud_repo, categoria_repo, usuario_repo, auth_service
    )

    menu = MenuConsola(
        auth_service, usuario_service, categoria_service, solicitud_service
    )
    menu.iniciar()

if __name__ == "__main__":
    main()

def main():
    # 1. Base de datos y repositorios
    db = DatabaseManager()
    usuario_repo = UsuarioRepository(db)
    categoria_repo = CategoriaRepository(db)

    # 2. Servicios
    auth_service = AuthService(usuario_repo)
    usuario_service = UsuarioService(usuario_repo, auth_service)
    categoria_service = CategoriaService(categoria_repo, auth_service)

    # 3. Menú de consola
    menu = MenuConsola(auth_service, usuario_service, categoria_service)
    menu.iniciar()

if __name__ == "__main__":
    main()